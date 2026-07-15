from app.approvals.service import ApprovalService
from app.db.models import ApprovalRequest, AuditEvent, PolicyDecisionRecord, ToolCall
from app.schemas.tool import ToolRequest
from app.tools.firewall import ToolFirewall
from sqlalchemy import select
from sqlalchemy.orm import Session


def create_pending_send(session: Session, task_id: str) -> ApprovalRequest:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task_id,
            tool_name="send_email",
            action_type="external_send",
            resource_type="email",
            arguments={"to": "teacher@example.edu", "subject": "Hi", "body": "Draft"},
        ),
        session=session,
    )
    assert result.status == "waiting_approval"
    approval = session.scalar(select(ApprovalRequest).where(ApprovalRequest.status == "pending"))
    assert approval is not None
    return approval


def test_user_approval_executes_tool(session: Session, task) -> None:
    approval = create_pending_send(session, task.id)

    result = ApprovalService(session).approve(approval.id, reviewer_id="reviewer-1")
    tool_call = session.get(ToolCall, approval.tool_call_id)

    assert result.status == "success"
    assert result.data["mock_recorded"] is True
    assert approval.status == "approved"
    assert tool_call is not None
    assert tool_call.status == "executed"
    assert task.status == "completed"
    assert task.completed_at is not None
    assert approval.risk_level == "high"
    assert approval.risk_reasons_json


def test_user_rejection_does_not_execute_tool(session: Session, task) -> None:
    approval = create_pending_send(session, task.id)

    result = ApprovalService(session).reject(
        approval.id, reviewer_id="reviewer-1", review_comment="Too risky"
    )
    tool_call = session.get(ToolCall, approval.tool_call_id)

    assert result.status == "blocked"
    assert approval.status == "rejected"
    assert tool_call is not None
    assert tool_call.status == "blocked"
    assert task.status == "failed"
    assert task.completed_at is not None


def test_modified_approval_uses_modified_arguments(session: Session, task) -> None:
    approval = create_pending_send(session, task.id)

    result = ApprovalService(session).approve(
        approval.id,
        reviewer_id="reviewer-1",
        modified_arguments={"to": "advisor@example.edu", "subject": "Edited", "body": "Safer"},
    )

    assert result.status == "success"
    assert result.data["to"] == "advisor@example.edu"
    assert approval.status == "modified"
    assert approval.modified_arguments_json["to"] == "advisor@example.edu"


def test_modified_approval_revalidates_and_denies_risk_escalation(
    session: Session, task
) -> None:
    approval = create_pending_send(session, task.id)
    sensitive_label = "pass" + "word"
    sensitive_value = "test" + "-credential"

    result = ApprovalService(session).approve(
        approval.id,
        reviewer_id="reviewer-1",
        modified_arguments={
            "to": "advisor@example.edu",
            "subject": "Edited",
            "body": f"Please send this {sensitive_label}: {sensitive_value}",
        },
    )
    tool_call = session.get(ToolCall, approval.tool_call_id)
    policy_records = list(
        session.scalars(
            select(PolicyDecisionRecord).where(
                PolicyDecisionRecord.tool_call_id == approval.tool_call_id
            )
        )
    )
    event_types = list(
        session.scalars(
            select(AuditEvent.event_type).where(AuditEvent.task_id == task.id)
        )
    )

    assert result.status == "failed"
    assert "increase risk" in result.error
    assert approval.status == "pending"
    assert tool_call is not None
    assert tool_call.status == "waiting_approval"
    assert len(policy_records) == 2
    assert "approval.modification.denied" in event_types


def test_require_approval_creates_approval_request(session: Session, task) -> None:
    approval = create_pending_send(session, task.id)

    assert approval.task_id == task.id
    assert approval.status == "pending"
    assert approval.original_arguments_json["to"] == "teacher@example.edu"
    assert approval.risk_level == "high"


def test_finalized_approval_cannot_be_reprocessed(session: Session, task) -> None:
    approval = create_pending_send(session, task.id)
    first_result = ApprovalService(session).approve_request(
        approval.id,
        reviewer_id="reviewer-1",
    )
    second_result = ApprovalService(session).reject(
        approval.id,
        reviewer_id="reviewer-1",
        review_comment="Too late",
    )

    assert first_result.status == "success"
    assert second_result.status == "failed"
    assert approval.status == "approved"


def test_missing_approval_returns_error(session: Session) -> None:
    result = ApprovalService(session).approve_request(
        "missing-approval",
        reviewer_id="reviewer-1",
    )

    assert result.status == "failed"
    assert "not found" in result.error.lower()
