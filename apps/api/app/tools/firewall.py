from sqlalchemy.orm import Session

from app.approvals.service import ApprovalService
from app.audit.logger import AuditLogger
from app.core.errors import AgentSentinelError, ToolExecutionError, ToolNotFoundError
from app.core.security import new_id, utcnow
from app.db.models import PolicyDecisionRecord, ToolCall
from app.policy.engine import PolicyEngine
from app.schemas.policy import PolicyDecision
from app.schemas.tool import ToolRequest, ToolResult
from app.tools.registry import ToolRegistry, default_registry


class ToolFirewall:
    def __init__(
        self,
        policy_engine: PolicyEngine | None = None,
        registry: ToolRegistry | None = None,
    ) -> None:
        self.policy_engine = policy_engine or PolicyEngine()
        self.registry = registry or default_registry

    def intercept(self, request: ToolRequest, session: Session | None = None) -> ToolResult:
        decision = self.policy_engine.evaluate(request)
        tool_call_id = new_id()
        tool_call: ToolCall | None = None

        if session is not None:
            tool_call = self._persist_tool_call(session, request, decision)
            tool_call_id = tool_call.id
            audit_logger = AuditLogger(session)
            audit_logger.write(
                task_id=request.task_id,
                event_type="tool.proposed",
                actor_type=request.requested_by,
                actor_id=request.user_id,
                payload={
                    "tool_call_id": tool_call_id,
                    "tool_name": request.tool_name,
                    "action_type": request.action_type,
                    "resource_type": request.resource_type,
                    "resource_id": request.resource_id,
                    "arguments": request.arguments,
                },
            )
            audit_logger.write(
                task_id=request.task_id,
                event_type="policy.evaluated",
                actor_type="policy",
                actor_id="policy-engine",
                payload={
                    "tool_call_id": tool_call_id,
                    "tool_name": request.tool_name,
                    "decision": decision.decision,
                    "risk_level": decision.risk_level,
                    "reasons": decision.reasons,
                    "matched_rules": decision.matched_rules,
                },
            )
            session.flush()

        if decision.decision == "block":
            self._update_status(session, tool_call, "blocked")
            if session is not None:
                AuditLogger(session).write(
                    task_id=request.task_id,
                    event_type="tool.blocked",
                    actor_type="policy",
                    actor_id="policy-engine",
                    payload={
                        "tool_call_id": tool_call_id,
                        "tool_name": request.tool_name,
                        "risk_level": decision.risk_level,
                        "reasons": decision.reasons,
                    },
                )
            return ToolResult(
                tool_call_id=tool_call_id,
                status="blocked",
                error="; ".join(decision.reasons),
            )

        if decision.decision == "require_approval":
            if session is not None and tool_call is not None:
                approval = ApprovalService(session, registry=self.registry).create_approval_request(
                    tool_call=tool_call,
                    policy_decision=decision,
                    requested_by_agent=request.requested_by,
                )
                self._update_status(session, tool_call, "waiting_approval", flush=False)
                AuditLogger(session).write(
                    task_id=request.task_id,
                    event_type="tool.waiting_approval",
                    actor_type="system",
                    actor_id="tool-firewall",
                    payload={
                        "approval_id": approval.id,
                        "tool_call_id": tool_call.id,
                        "tool_name": request.tool_name,
                        "risk_level": decision.risk_level,
                        "reasons": decision.reasons,
                    },
                )
                session.flush()
            return ToolResult(
                tool_call_id=tool_call_id,
                status="waiting_approval",
                data={"risk_reasons": decision.reasons},
            )

        executable_request = decision.transformed_request or request
        connector_name = _connector_name_for_tool(executable_request.tool_name)
        if session is not None:
            audit_logger = AuditLogger(session)
            audit_logger.write(
                task_id=request.task_id,
                event_type="tool.allowed",
                actor_type="policy",
                actor_id="policy-engine",
                payload={
                    "tool_call_id": tool_call_id,
                    "tool_name": executable_request.tool_name,
                    "risk_level": decision.risk_level,
                    "decision": decision.decision,
                },
            )
            if connector_name:
                audit_logger.write(
                    task_id=request.task_id,
                    event_type="connector.called",
                    actor_type="connector",
                    actor_id=connector_name,
                    payload={
                        "connector_name": connector_name,
                        "tool_call_id": tool_call_id,
                        "tool_name": executable_request.tool_name,
                        "capability_name": executable_request.tool_name,
                    },
                )
        try:
            data = self.registry.execute(executable_request)
        except (AgentSentinelError, ToolNotFoundError, ToolExecutionError) as exc:
            self._update_status(session, tool_call, "failed")
            if session is not None:
                audit_logger = AuditLogger(session)
                if connector_name:
                    audit_logger.write(
                        task_id=request.task_id,
                        event_type="connector.failed",
                        actor_type="connector",
                        actor_id=connector_name,
                        payload={
                            "connector_name": connector_name,
                            "tool_call_id": tool_call_id,
                            "tool_name": executable_request.tool_name,
                            "error": str(exc),
                        },
                    )
                audit_logger.write(
                    task_id=request.task_id,
                    event_type="tool.failed",
                    actor_type="tool",
                    actor_id=executable_request.tool_name,
                    payload={
                        "tool_call_id": tool_call_id,
                        "tool_name": executable_request.tool_name,
                        "error": str(exc),
                    },
                )
            return ToolResult(tool_call_id=tool_call_id, status="failed", error=str(exc))

        self._update_status(session, tool_call, "executed")
        if session is not None:
            AuditLogger(session).write(
                task_id=request.task_id,
                event_type="tool.executed",
                actor_type="tool",
                actor_id=executable_request.tool_name,
                payload={
                    "tool_call_id": tool_call_id,
                    "tool_name": executable_request.tool_name,
                    "status": "success",
                    "data": data,
                },
            )
        return ToolResult(tool_call_id=tool_call_id, status="success", data=data)

    def _persist_tool_call(
        self, session: Session, request: ToolRequest, decision: PolicyDecision
    ) -> ToolCall:
        status = "proposed"
        if decision.decision == "allow" or decision.decision == "transform":
            status = "allowed"
        elif decision.decision == "block":
            status = "blocked"
        elif decision.decision == "require_approval":
            status = "waiting_approval"

        tool_call = ToolCall(
            task_id=request.task_id,
            tool_name=request.tool_name,
            action_type=request.action_type,
            resource_type=request.resource_type,
            resource_id=request.resource_id,
            arguments_json=request.arguments,
            status=status,
            risk_level=decision.risk_level,
            risk_reasons_json=decision.reasons,
        )
        session.add(tool_call)
        session.flush()
        policy_record = PolicyDecisionRecord(
            tool_call_id=tool_call.id,
            decision=decision.decision,
            reason="; ".join(decision.reasons),
            matched_rules_json=decision.matched_rules,
        )
        session.add(policy_record)
        session.flush()
        tool_call.policy_decision_id = policy_record.id
        session.flush()
        return tool_call

    def _update_status(
        self,
        session: Session | None,
        tool_call: ToolCall | None,
        status: str,
        *,
        flush: bool = True,
    ) -> None:
        if session is None or tool_call is None:
            return
        tool_call.status = status
        if status == "executed":
            tool_call.executed_at = utcnow()
        if flush:
            session.flush()


def _connector_name_for_tool(tool_name: str) -> str | None:
    if tool_name.startswith("github_"):
        return "github"
    return None
