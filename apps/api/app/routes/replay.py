from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.audit.replay import ReplayNotFoundError, build_task_replay, export_replay_markdown
from app.db.session import get_session
from app.schemas.replay import TaskReplay

router = APIRouter()


@router.get("/replay/{task_id}", response_model=TaskReplay)
def replay_task(task_id: str, session: Session = Depends(get_session)) -> TaskReplay:
    try:
        return build_task_replay(session, task_id)
    except ReplayNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/tasks/{task_id}/replay", response_model=TaskReplay)
def replay_task_from_task_path(
    task_id: str,
    session: Session = Depends(get_session),
) -> TaskReplay:
    return replay_task(task_id, session)


@router.get("/tasks/{task_id}/replay/export.json", response_model=TaskReplay)
def export_replay_json(task_id: str, session: Session = Depends(get_session)) -> TaskReplay:
    return replay_task(task_id, session)


@router.get("/tasks/{task_id}/replay/export.md")
def export_replay_markdown_route(
    task_id: str,
    session: Session = Depends(get_session),
) -> Response:
    replay = replay_task(task_id, session)
    return Response(
        content=export_replay_markdown(replay),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="replay-{task_id}.md"'},
    )
