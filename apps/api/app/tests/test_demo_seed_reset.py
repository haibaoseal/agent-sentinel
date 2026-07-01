from app.db.models import AgentTask, AuditEvent
from app.demo.service import get_demo_status, reset_demo, run_demo_scenario, seed_demo
from sqlalchemy import select
from sqlalchemy.orm import Session


def test_demo_seed_records_mock_data(session: Session) -> None:
    result = seed_demo(session)
    status = get_demo_status(session)

    assert result.seeded is True
    assert status.seeded is True
    assert "emails" in result.mock_data
    assert session.scalar(select(AuditEvent).where(AuditEvent.event_type == "demo.seeded"))


def test_demo_reset_removes_only_demo_tasks(session: Session) -> None:
    non_demo = AgentTask(
        title="Customer task",
        user_request="Please keep this task",
        status="pending",
    )
    session.add(non_demo)
    session.flush()
    run_demo_scenario(session, "email-safety")

    result = reset_demo(session)

    remaining_tasks = list(session.scalars(select(AgentTask)))
    assert result.reset is True
    assert result.deleted_demo_tasks == 1
    assert [task.id for task in remaining_tasks] == [non_demo.id]
    assert get_demo_status(session).demo_task_count == 0
