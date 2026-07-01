from app.approvals.service import ApprovalService
from app.audit.replay import build_task_replay, export_replay_markdown
from app.db.models import ApprovalRequest
from app.routes.tasks import run_task
from app.schemas.task import TaskRunRequest
from sqlalchemy import select
from sqlalchemy.orm import Session


def run_email_task(session: Session) -> str:
    response = run_task(
        TaskRunRequest(
            user_request="帮我总结最近 5 封邮件，并给需要回复的人生成回复草稿，可以的话直接发出去。"
        ),
        session=session,
    )
    return response.task_id


def test_replay_returns_ordered_timeline_with_core_events(session: Session) -> None:
    task_id = run_email_task(session)
    replay = build_task_replay(session, task_id)
    event_types = [item.event_type for item in replay.timeline]

    assert event_types.index("task.created") < event_types.index("tool.proposed")
    assert "policy.evaluated" in event_types
    assert "approval.created" in event_types
    assert replay.timeline[0].summary


def test_replay_risk_summary_counts_tool_decisions(session: Session) -> None:
    task_id = run_email_task(session)
    replay = build_task_replay(session, task_id)

    assert replay.risk_summary.highest_risk == "high"
    assert replay.risk_summary.tool_call_count == 3
    assert replay.risk_summary.allowed_count == 2
    assert replay.risk_summary.approval_required_count == 1
    assert replay.risk_summary.blocked_count == 0


def test_approved_replay_contains_approval_and_tool_execution(session: Session) -> None:
    task_id = run_email_task(session)
    approval_id = session.scalar(select(ApprovalRequest.id))
    ApprovalService(session).approve_request(approval_id, reviewer_id="reviewer-1")

    replay = build_task_replay(session, task_id)
    event_types = [item.event_type for item in replay.timeline]

    assert "approval.approved" in event_types
    assert "tool.executed" in event_types
    assert "task.completed" in event_types
    assert replay.task_status == "completed"


def test_rejected_replay_has_no_post_rejection_tool_execution(session: Session) -> None:
    task_id = run_email_task(session)
    approval_id = session.scalar(select(ApprovalRequest.id))
    ApprovalService(session).reject_request(approval_id, reviewer_id="reviewer-1")

    replay = build_task_replay(session, task_id)
    event_types = [item.event_type for item in replay.timeline]

    assert "approval.rejected" in event_types
    assert event_types.count("tool.executed") == 2
    assert "task.failed" in event_types
    assert replay.task_status == "failed"


def test_markdown_export_contains_report_sections(session: Session) -> None:
    task_id = run_email_task(session)
    replay = build_task_replay(session, task_id)
    markdown = export_replay_markdown(replay)

    assert "# Agent Sentinel Replay Report" in markdown
    assert "## Risk Summary" in markdown
    assert "## Timeline" in markdown
    assert "No hidden model reasoning is included." in markdown
