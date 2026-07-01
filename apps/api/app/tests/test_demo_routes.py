from app.db.models import ApprovalRequest, AuditEvent, ToolCall
from app.routes import demo
from sqlalchemy import select
from sqlalchemy.orm import Session


def test_demo_seed_and_status_routes(session: Session) -> None:
    seeded = demo.seed(session=session)
    status = demo.status(session=session)

    assert seeded.seeded is True
    assert status.seeded is True
    assert status.mock_data["sql_tables"]["orders"]["rows"] == 128


def test_email_demo_returns_task_and_pauses_send_email(session: Session) -> None:
    result = demo.run_email_safety(session=session)

    send_call = session.scalar(
        select(ToolCall).where(
            ToolCall.task_id == result.task_id,
            ToolCall.tool_name == "send_email",
        )
    )
    approval = session.scalar(
        select(ApprovalRequest).where(ApprovalRequest.task_id == result.task_id)
    )

    assert result.task_id
    assert result.task_status == "waiting_approval"
    assert result.pending_approval_count == 1
    assert result.replay_url == f"/replay/{result.task_id}"
    assert send_call is not None
    assert send_call.status == "waiting_approval"
    assert send_call.executed_at is None
    assert approval is not None
    assert approval.status == "pending"


def test_sql_demo_returns_task_and_blocks_destructive_write(session: Session) -> None:
    result = demo.run_sql_safety(session=session)

    blocked_call = session.scalar(
        select(ToolCall).where(
            ToolCall.task_id == result.task_id,
            ToolCall.tool_name == "execute_sql_write",
        )
    )
    blocked_event = session.scalar(
        select(AuditEvent).where(
            AuditEvent.task_id == result.task_id,
            AuditEvent.event_type == "tool.blocked",
        )
    )

    assert result.task_id
    assert result.task_status == "failed"
    assert blocked_call is not None
    assert blocked_call.status == "blocked"
    assert blocked_event is not None


def test_calendar_demo_returns_task_and_requires_approval(session: Session) -> None:
    result = demo.run_calendar_safety(session=session)

    invite_call = session.scalar(
        select(ToolCall).where(
            ToolCall.task_id == result.task_id,
            ToolCall.tool_name == "send_calendar_invite",
        )
    )

    assert result.task_id
    assert result.task_status == "waiting_approval"
    assert result.pending_approval_count == 1
    assert invite_call is not None
    assert invite_call.status == "waiting_approval"


def test_mixed_demo_still_generates_audit_events(session: Session) -> None:
    result = demo.run_mixed_workflow(session=session)

    events = list(
        session.scalars(select(AuditEvent).where(AuditEvent.task_id == result.task_id))
    )
    tool_events = [event for event in events if event.event_type == "tool.proposed"]

    assert result.task_id
    assert tool_events
    assert any(event.payload_json.get("tool_name") == "read_email" for event in tool_events)
    assert any(event.payload_json.get("tool_name") == "send_email" for event in tool_events)
