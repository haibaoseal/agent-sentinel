from app.approvals.service import ApprovalService
from app.audit.logger import AuditLogger
from app.audit.replay import get_replay_events, verify_hash_chain
from app.db.models import ApprovalRequest
from app.schemas.tool import ToolRequest
from app.tools.firewall import ToolFirewall
from sqlalchemy import select
from sqlalchemy.orm import Session


def test_audit_events_write_hash_chain(session: Session, task) -> None:
    logger = AuditLogger(session)
    logger.write(
        task_id=task.id,
        event_type="task.created",
        actor_type="user",
        payload={"step": 1},
    )
    logger.write(
        task_id=task.id,
        event_type="tool.policy_decision",
        actor_type="policy",
        payload={"step": 2},
    )

    events = get_replay_events(session, task.id)

    assert len(events) == 2
    assert events[0].prev_hash == "GENESIS"
    assert events[1].prev_hash == events[0].event_hash
    assert verify_hash_chain(events) is True


def test_replay_detects_tampered_payload(session: Session, task) -> None:
    logger = AuditLogger(session)
    logger.write(
        task_id=task.id,
        event_type="task.created",
        actor_type="user",
        payload={"step": 1},
    )
    events = get_replay_events(session, task.id)
    events[0].payload_json = {"step": "tampered"}

    assert verify_hash_chain(events) is False


def test_replay_detects_tampered_event_type(session: Session, task) -> None:
    logger = AuditLogger(session)
    logger.write(
        task_id=task.id,
        event_type="tool.blocked",
        actor_type="policy",
        payload={"tool_call_id": "tool-1"},
    )
    events = get_replay_events(session, task.id)
    events[0].event_type = "tool.executed"

    assert verify_hash_chain(events) is False


def test_approval_created_and_approved_are_audited(session: Session, task) -> None:
    ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="send_email",
            action_type="external_send",
            arguments={"to": "teacher@example.edu"},
        ),
        session=session,
    )
    events = get_replay_events(session, task.id)
    event_types = [event.event_type for event in events]

    assert "approval.created" in event_types


def test_approval_approved_and_tool_executed_are_audited(session: Session, task) -> None:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="send_email",
            action_type="external_send",
            arguments={"to": "teacher@example.edu"},
        ),
        session=session,
    )
    approval_id = session.scalar(select(ApprovalRequest.id))
    ApprovalService(session).approve_request(approval_id, reviewer_id="reviewer-1")
    events = get_replay_events(session, task.id)
    event_types = [event.event_type for event in events]

    assert result.status == "waiting_approval"
    assert "approval.approved" in event_types
    assert "tool.executed" in event_types


def test_rejected_tool_has_no_tool_executed_event(session: Session, task) -> None:
    ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="send_email",
            action_type="external_send",
            arguments={"to": "teacher@example.edu"},
        ),
        session=session,
    )
    approval_id = session.scalar(select(ApprovalRequest.id))
    ApprovalService(session).reject_request(approval_id, reviewer_id="reviewer-1")
    events = get_replay_events(session, task.id)
    event_types = [event.event_type for event in events]

    assert "approval.rejected" in event_types
    assert "tool.executed" not in event_types
