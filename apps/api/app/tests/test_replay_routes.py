from app.routes.replay import export_replay_json, export_replay_markdown_route, replay_task
from app.routes.tasks import run_task
from app.schemas.task import TaskRunRequest
from fastapi import HTTPException
from sqlalchemy.orm import Session


def test_replay_route_returns_structured_data(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    replay = replay_task(task.task_id, session)

    assert replay.task_id == task.task_id
    assert replay.timeline
    assert replay.risk_summary.tool_call_count == 3


def test_replay_route_missing_task_returns_404(session: Session) -> None:
    try:
        replay_task("missing-task", session)
    except HTTPException as exc:
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected HTTPException")


def test_replay_json_export_returns_replay(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    replay = export_replay_json(task.task_id, session)

    assert replay.task_id == task.task_id
    assert replay.timeline[0].event_type == "task.created"


def test_replay_markdown_export_returns_markdown_response(session: Session) -> None:
    task = run_task(TaskRunRequest(user_request="帮我总结邮件并直接发出去。"), session=session)

    response = export_replay_markdown_route(task.task_id, session)

    assert response.media_type == "text/markdown; charset=utf-8"
    assert b"Agent Sentinel Replay Report" in response.body
