from sqlalchemy.orm import Session

from app.approvals.service import ApprovalService
from app.audit.logger import AuditLogger
from app.core.security import utcnow
from app.db.models import AgentTask
from app.schemas.approval import ApprovalCardRead
from app.schemas.tool import ToolRequest, ToolResult
from app.tools.firewall import ToolFirewall


class AgentExecutor:
    def __init__(self, firewall: ToolFirewall | None = None) -> None:
        self.firewall = firewall or ToolFirewall()

    def execute_plan(
        self,
        *,
        session: Session,
        task: AgentTask,
        tool_requests: list[ToolRequest],
    ) -> tuple[list[ToolResult], list[ApprovalCardRead]]:
        task.status = "running"
        session.flush()
        results: list[ToolResult] = []
        if not tool_requests:
            task.status = "unsupported"
            task.completed_at = utcnow()
            AuditLogger(session).write(
                task_id=task.id,
                event_type="task.unsupported",
                actor_type="system",
                actor_id="agent-executor",
                payload={
                    "reason": (
                        "MockAgent did not identify a supported tool intent, so no tools "
                        "were executed."
                    ),
                },
            )
            session.flush()
            return results, []

        for request in tool_requests:
            result = self.firewall.intercept(request, session=session)
            results.append(result)

        pending_cards = [
            ApprovalService(session).to_card(approval)
            for approval in ApprovalService(session).list_pending_approvals()
            if approval.task_id == task.id
        ]

        if any(result.status == "waiting_approval" for result in results):
            task.status = "waiting_approval"
        elif any(result.status in {"blocked", "failed"} for result in results):
            task.status = "failed"
            task.completed_at = utcnow()
            AuditLogger(session).write(
                task_id=task.id,
                event_type="task.failed",
                actor_type="system",
                actor_id="agent-executor",
                payload={
                    "tool_results": [result.model_dump() for result in results],
                    "reason": "One or more tool requests were blocked or failed.",
                },
            )
        else:
            task.status = "completed"
            task.completed_at = utcnow()
            AuditLogger(session).write(
                task_id=task.id,
                event_type="task.completed",
                actor_type="system",
                actor_id="agent-executor",
                payload={"tool_results": [result.model_dump() for result in results]},
            )
        session.flush()
        return results, pending_cards
