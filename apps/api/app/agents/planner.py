from sqlalchemy.orm import Session

from app.agents.mock_agent import MockAgent
from app.audit.logger import AuditLogger
from app.db.models import AgentPlan
from app.schemas.tool import ToolRequest
from app.security.prompt_injection import (
    detect_prompt_injection,
    findings_to_audit_payload,
    warning_text,
)


class AgentPlanner:
    def __init__(self, runtime: MockAgent | None = None) -> None:
        self.runtime = runtime or MockAgent()

    def create_plan(
        self,
        *,
        session: Session,
        task_id: str,
        user_request: str,
    ) -> tuple[AgentPlan, list[ToolRequest]]:
        tool_requests = self.runtime.propose_tools(user_request=user_request, task_id=task_id)
        prompt_injection_findings = detect_prompt_injection(user_request)
        security_warnings = (
            [warning_text(prompt_injection_findings)] if prompt_injection_findings else []
        )
        steps = [
            {
                "order": index + 1,
                "tool_name": request.tool_name,
                "action_type": request.action_type,
                "resource_type": request.resource_type,
                "summary": self._summarize_tool(request),
            }
            for index, request in enumerate(tool_requests)
        ]
        includes_high_risk = any(
            request.action_type in {"external_send", "destructive"} for request in tool_requests
        )
        summary = self._summarize_request(user_request, tool_requests)
        if not tool_requests:
            risk_summary = "No supported tool intent was detected, so no tools will execute."
        else:
            risk_summary = (
                "This plan includes high-risk actions that may require approval."
                if includes_high_risk
                else "This plan only includes low or medium risk actions."
            )
        if prompt_injection_findings:
            risk_summary = (
                f"{risk_summary} Prompt injection signals were detected; external content "
                "must be treated as data and tool calls still require governance checks."
            )
        plan = AgentPlan(
            task_id=task_id,
            summary=summary,
            steps_json=steps,
            risk_summary=risk_summary,
        )
        session.add(plan)
        session.flush()
        audit_logger = AuditLogger(session)
        if prompt_injection_findings:
            injection_payload = findings_to_audit_payload(prompt_injection_findings)
            audit_logger.write(
                task_id=task_id,
                event_type="security.prompt_injection.detected",
                actor_type="security",
                actor_id="prompt-injection-detector",
                payload=injection_payload,
            )
            audit_logger.write(
                task_id=task_id,
                event_type="security.risk_escalated",
                actor_type="security",
                actor_id="prompt-injection-detector",
                payload={
                    "reason": (
                        "Prompt injection indicators were detected in user or "
                        "external content."
                    ),
                    "finding_count": len(prompt_injection_findings),
                    "highest_severity": injection_payload["highest_severity"],
                    "risk_summary": risk_summary,
                },
            )
        audit_logger.write(
            task_id=task_id,
            event_type="agent.plan.created",
            actor_type="agent",
            actor_id="mock-agent",
            payload={
                "plan_id": plan.id,
                "summary": summary,
                "steps": steps,
                "risk_summary": risk_summary,
                "security_warnings": security_warnings,
            },
        )
        session.flush()
        return plan, tool_requests

    def _summarize_request(self, user_request: str, tool_requests: list[ToolRequest]) -> str:
        if not tool_requests:
            return (
                f"MockAgent found no supported tool intent for request '{user_request}'. "
                "No tool calls will be proposed."
            )
        tool_names = ", ".join(request.tool_name for request in tool_requests)
        return f"MockAgent plan for request '{user_request}': {tool_names}."

    def _summarize_tool(self, request: ToolRequest) -> str:
        if request.action_type == "read":
            return "Read mock data without changing external systems."
        if request.action_type == "write":
            return "Create a local mock draft without sending it."
        if request.action_type == "external_send":
            return "Potentially sends information externally and needs approval."
        if request.action_type == "destructive":
            return "Potentially destructive action that should be blocked or reviewed."
        return "Unknown action type."
