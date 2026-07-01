from app.routes.audit import get_audit_event, list_audit_events, list_task_audit_events
from app.routes.tasks import run_task
from app.schemas.task import TaskRunRequest
from sqlalchemy.orm import Session


def test_audit_events_can_filter_by_task_id(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    events = list_task_audit_events(task.task_id, session=session)

    assert events
    assert all(event.task_id == task.task_id for event in events)


def test_audit_events_can_filter_by_event_type(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    events = list_audit_events(
        task_id=task.task_id,
        event_type="policy.evaluated",
        session=session,
    )

    assert len(events) == 3
    assert all(event.event_type == "policy.evaluated" for event in events)


def test_audit_events_can_filter_by_actor_type(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    events = list_audit_events(
        task_id=task.task_id,
        actor_type="policy",
        session=session,
    )

    assert events
    assert all(event.actor_type == "policy" for event in events)


def test_audit_event_detail_returns_event(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)
    event = list_task_audit_events(task.task_id, session=session)[0]

    detail = get_audit_event(event.id, session=session)

    assert detail.id == event.id
