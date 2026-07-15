from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit.logger import AuditLogger
from app.core.errors import ToolExecutionError, ToolNotFoundError
from app.core.security import utcnow
from app.db.models import AgentTask, ApprovalRequest, PolicyDecisionRecord, ToolCall
from app.policy.engine import PolicyEngine
from app.schemas.approval import ApprovalCardRead
from app.schemas.policy import PolicyDecision
from app.schemas.tool import ToolRequest, ToolResult
from app.tools.registry import ToolRegistry, default_registry

FINAL_APPROVAL_STATUSES = {"approved", "modified", "rejected", "expired"}
RISK_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


class ApprovalService:
    def __init__(self, session: Session, registry: ToolRegistry | None = None) -> None:
        self.session = session
        self.registry = registry or default_registry

    def create_approval_request(
        self,
        tool_call: ToolCall,
        policy_decision: PolicyDecision,
        requested_by_agent: str = "agent",
    ) -> ApprovalRequest:
        approval = ApprovalRequest(
            tool_call_id=tool_call.id,
            task_id=tool_call.task_id,
            requested_by_agent=requested_by_agent,
            status="pending",
            original_arguments_json=tool_call.arguments_json,
            risk_level=policy_decision.risk_level,
            risk_reasons_json=policy_decision.reasons,
        )
        self.session.add(approval)
        self.session.flush()
        AuditLogger(self.session).write(
            task_id=tool_call.task_id,
            event_type="approval.created",
            actor_type="system",
            actor_id="approval-service",
            payload={
                "approval_id": approval.id,
                "tool_call_id": tool_call.id,
                "tool_name": tool_call.tool_name,
                "risk_level": policy_decision.risk_level,
                "risk_reasons": policy_decision.reasons,
                "original_arguments": tool_call.arguments_json,
            },
        )
        self.session.flush()
        return approval

    def list_pending_approvals(self, user_id: str | None = None) -> list[ApprovalRequest]:
        return list(
            self.session.scalars(
                select(ApprovalRequest)
                .where(ApprovalRequest.status == "pending")
                .order_by(ApprovalRequest.created_at.asc())
            )
        )

    def list_approvals(self) -> list[ApprovalRequest]:
        return list(
            self.session.scalars(
                select(ApprovalRequest).order_by(ApprovalRequest.created_at.desc())
            )
        )

    def get_approval(self, approval_id: str) -> ApprovalRequest | None:
        return self.session.get(ApprovalRequest, approval_id)

    def to_card(self, approval: ApprovalRequest) -> ApprovalCardRead:
        tool_call = self.session.get(ToolCall, approval.tool_call_id)
        return ApprovalCardRead(
            approval_id=approval.id,
            task_id=approval.task_id,
            tool_call_id=approval.tool_call_id,
            tool_name=tool_call.tool_name if tool_call else "unknown",
            action_type=tool_call.action_type if tool_call else "unknown",
            risk_level=approval.risk_level,
            risk_reasons=approval.risk_reasons_json,
            original_arguments=approval.original_arguments_json,
            modified_arguments=approval.modified_arguments_json,
            status=approval.status,
            created_at=approval.created_at,
            reviewed_at=approval.reviewed_at,
        )

    def approve_request(
        self,
        approval_id: str,
        reviewer_id: str,
        comment: str | None = None,
    ) -> ToolResult:
        return self._approve_and_execute(
            approval_id=approval_id,
            reviewer_id=reviewer_id,
            comment=comment,
            modified_arguments=None,
        )

    def approve_with_modifications(
        self,
        approval_id: str,
        reviewer_id: str,
        modified_arguments: dict,
        comment: str | None = None,
    ) -> ToolResult:
        return self._approve_and_execute(
            approval_id=approval_id,
            reviewer_id=reviewer_id,
            comment=comment,
            modified_arguments=modified_arguments,
        )

    def reject_request(
        self,
        approval_id: str,
        reviewer_id: str,
        comment: str | None = None,
    ) -> ApprovalRequest | None:
        approval = self.session.get(ApprovalRequest, approval_id)
        if approval is None:
            return None
        tool_call = self.session.get(ToolCall, approval.tool_call_id)
        if approval.status in FINAL_APPROVAL_STATUSES:
            AuditLogger(self.session).write(
                task_id=approval.task_id,
                event_type="approval.rejected.denied",
                actor_type="system",
                actor_id="approval-service",
                payload={
                    "approval_id": approval.id,
                    "status": approval.status,
                    "reason": "Approval request is already finalized.",
                },
            )
            self.session.flush()
            return approval

        approval.status = "rejected"
        approval.reviewer_id = reviewer_id
        approval.review_comment = comment
        approval.reviewed_at = utcnow()
        if tool_call is not None:
            tool_call.status = "blocked"
        AuditLogger(self.session).write(
            task_id=approval.task_id,
            event_type="approval.rejected",
            actor_type="user",
            actor_id=reviewer_id,
            payload={
                "approval_id": approval.id,
                "tool_call_id": approval.tool_call_id,
                "review_comment": comment,
            },
        )
        self._refresh_task_status_after_review(approval.task_id)
        self.session.flush()
        return approval

    def approve(
        self,
        approval_id: str,
        *,
        reviewer_id: str,
        review_comment: str | None = None,
        modified_arguments: dict | None = None,
    ) -> ToolResult:
        if modified_arguments is not None:
            return self.approve_with_modifications(
                approval_id,
                reviewer_id=reviewer_id,
                modified_arguments=modified_arguments,
                comment=review_comment,
            )
        return self.approve_request(approval_id, reviewer_id=reviewer_id, comment=review_comment)

    def reject(
        self,
        approval_id: str,
        *,
        reviewer_id: str,
        review_comment: str | None = None,
    ) -> ToolResult:
        approval = self.reject_request(
            approval_id,
            reviewer_id=reviewer_id,
            comment=review_comment,
        )
        if approval is None:
            return ToolResult(tool_call_id="", status="failed", error="Approval request not found.")
        if approval.status != "rejected":
            return ToolResult(
                tool_call_id=approval.tool_call_id,
                status="failed",
                error=f"Approval request is already {approval.status}.",
            )
        return ToolResult(
            tool_call_id=approval.tool_call_id,
            status="blocked",
            error="Approval rejected.",
        )

    def list_pending(self) -> list[ApprovalRequest]:
        return self.list_pending_approvals()

    def _approve_and_execute(
        self,
        *,
        approval_id: str,
        reviewer_id: str,
        comment: str | None,
        modified_arguments: dict | None,
    ) -> ToolResult:
        approval = self.session.get(ApprovalRequest, approval_id)
        if approval is None:
            return ToolResult(tool_call_id="", status="failed", error="Approval request not found.")
        tool_call = self.session.get(ToolCall, approval.tool_call_id)
        if tool_call is None:
            return ToolResult(tool_call_id="", status="failed", error="Tool call not found.")
        if approval.status in FINAL_APPROVAL_STATUSES:
            AuditLogger(self.session).write(
                task_id=approval.task_id,
                event_type="approval.approved.denied",
                actor_type="system",
                actor_id="approval-service",
                payload={
                    "approval_id": approval.id,
                    "status": approval.status,
                    "reason": "Approval request is already finalized.",
                },
            )
            self.session.flush()
            return ToolResult(
                tool_call_id=tool_call.id,
                status="failed",
                error=f"Approval request is already {approval.status}.",
            )

        arguments = modified_arguments or approval.original_arguments_json
        request = ToolRequest(
            task_id=approval.task_id,
            tool_name=tool_call.tool_name,
            action_type=tool_call.action_type,
            resource_type=tool_call.resource_type,
            resource_id=tool_call.resource_id,
            arguments=arguments,
            requested_by=approval.requested_by_agent,
        )
        if modified_arguments is not None:
            modified_policy = PolicyEngine().evaluate(request)
            self._persist_modified_policy_decision(
                approval=approval,
                tool_call=tool_call,
                policy_decision=modified_policy,
            )
            denial_reason = self._modified_policy_denial_reason(
                approval=approval,
                policy_decision=modified_policy,
            )
            if denial_reason is not None:
                AuditLogger(self.session).write(
                    task_id=approval.task_id,
                    event_type="approval.modification.denied",
                    actor_type="policy",
                    actor_id="policy-engine",
                    payload={
                        "approval_id": approval.id,
                        "tool_call_id": tool_call.id,
                        "tool_name": tool_call.tool_name,
                        "decision": modified_policy.decision,
                        "risk_level": modified_policy.risk_level,
                        "reasons": modified_policy.reasons,
                        "denial_reason": denial_reason,
                        "modified_arguments": modified_arguments,
                    },
                )
                self.session.flush()
                return ToolResult(
                    tool_call_id=tool_call.id,
                    status="failed",
                    error=denial_reason,
                )
            tool_call.arguments_json = modified_arguments
            tool_call.risk_level = modified_policy.risk_level
            tool_call.risk_reasons_json = modified_policy.reasons

        approval.status = "modified" if modified_arguments else "approved"
        approval.modified_arguments_json = modified_arguments
        approval.reviewer_id = reviewer_id
        approval.review_comment = comment
        approval.reviewed_at = utcnow()

        try:
            data = self.registry.execute(request)
        except (ToolNotFoundError, ToolExecutionError) as exc:
            tool_call.status = "failed"
            AuditLogger(self.session).write(
                task_id=approval.task_id,
                event_type="tool.failed",
                actor_type="tool",
                actor_id=tool_call.tool_name,
                payload={
                    "approval_id": approval.id,
                    "tool_call_id": tool_call.id,
                    "error": str(exc),
                },
            )
            self._refresh_task_status_after_review(approval.task_id)
            self.session.flush()
            return ToolResult(tool_call_id=tool_call.id, status="failed", error=str(exc))

        tool_call.status = "executed"
        tool_call.executed_at = utcnow()
        AuditLogger(self.session).write(
            task_id=approval.task_id,
            event_type="approval.modified" if modified_arguments else "approval.approved",
            actor_type="user",
            actor_id=reviewer_id,
            payload={
                "approval_id": approval.id,
                "tool_call_id": tool_call.id,
                "modified": modified_arguments is not None,
                "review_comment": comment,
                "original_arguments": approval.original_arguments_json,
                "modified_arguments": modified_arguments,
            },
        )
        AuditLogger(self.session).write(
            task_id=approval.task_id,
            event_type="tool.executed",
            actor_type="tool",
            actor_id=tool_call.tool_name,
            payload={
                "approval_id": approval.id,
                "tool_call_id": tool_call.id,
                "tool_name": tool_call.tool_name,
                "status": "success",
                "data": data,
            },
        )
        self._refresh_task_status_after_review(approval.task_id)
        self.session.flush()
        return ToolResult(tool_call_id=tool_call.id, status="success", data=data)

    def _persist_modified_policy_decision(
        self,
        *,
        approval: ApprovalRequest,
        tool_call: ToolCall,
        policy_decision: PolicyDecision,
    ) -> None:
        policy_record = PolicyDecisionRecord(
            tool_call_id=tool_call.id,
            decision=policy_decision.decision,
            reason="; ".join(policy_decision.reasons),
            matched_rules_json=policy_decision.matched_rules,
        )
        self.session.add(policy_record)
        self.session.flush()
        AuditLogger(self.session).write(
            task_id=approval.task_id,
            event_type="policy.evaluated",
            actor_type="policy",
            actor_id="policy-engine",
            payload={
                "approval_id": approval.id,
                "tool_call_id": tool_call.id,
                "tool_name": tool_call.tool_name,
                "decision": policy_decision.decision,
                "risk_level": policy_decision.risk_level,
                "reasons": policy_decision.reasons,
                "matched_rules": policy_decision.matched_rules,
                "review_phase": "modified_approval",
            },
        )

    def _modified_policy_denial_reason(
        self,
        *,
        approval: ApprovalRequest,
        policy_decision: PolicyDecision,
    ) -> str | None:
        if policy_decision.decision == "block":
            return "Modified arguments are blocked by policy and were not executed."
        original_risk = RISK_ORDER.get(approval.risk_level, 1)
        modified_risk = RISK_ORDER.get(policy_decision.risk_level, 1)
        if modified_risk > original_risk:
            return (
                "Modified arguments increase risk beyond the original approval and "
                "require a new review."
            )
        return None

    def _refresh_task_status_after_review(self, task_id: str | None) -> None:
        if task_id is None:
            return

        task = self.session.get(AgentTask, task_id)
        if task is None:
            return

        approvals = list(
            self.session.scalars(
                select(ApprovalRequest)
                .where(ApprovalRequest.task_id == task_id)
                .order_by(ApprovalRequest.created_at.asc())
            )
        )
        if any(approval.status == "pending" for approval in approvals):
            task.status = "waiting_approval"
            return

        tool_calls = list(
            self.session.scalars(
                select(ToolCall)
                .where(ToolCall.task_id == task_id)
                .order_by(ToolCall.created_at.asc())
            )
        )
        if any(call.status in {"blocked", "failed"} for call in tool_calls):
            if task.status != "failed":
                task.status = "failed"
                task.completed_at = utcnow()
                AuditLogger(self.session).write(
                    task_id=task.id,
                    event_type="task.failed",
                    actor_type="system",
                    actor_id="approval-service",
                    payload={
                        "reason": "Approval review blocked or failed a tool call.",
                        "tool_call_ids": [call.id for call in tool_calls],
                    },
                )
            return

        if tool_calls and all(call.status == "executed" for call in tool_calls):
            if task.status != "completed":
                task.status = "completed"
                task.completed_at = utcnow()
                AuditLogger(self.session).write(
                    task_id=task.id,
                    event_type="task.completed",
                    actor_type="system",
                    actor_id="approval-service",
                    payload={
                        "reason": "All approval-gated tool calls were reviewed and executed.",
                        "tool_call_ids": [call.id for call in tool_calls],
                    },
                )
