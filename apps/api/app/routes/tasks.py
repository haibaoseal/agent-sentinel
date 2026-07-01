from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.executor import AgentExecutor
from app.agents.planner import AgentPlanner
from app.audit.logger import AuditLogger
from app.db.models import AgentTask
from app.db.session import get_session
from app.schemas.task import TaskCreate, TaskRead, TaskRunRequest, TaskRunResponse

router = APIRouter()


@router.post("", response_model=TaskRead)
def create_task(payload: TaskCreate, session: Session = Depends(get_session)) -> AgentTask:
    task = AgentTask(
        user_id=payload.user_id,
        title=payload.title,
        user_request=payload.user_request,
        agent_type=payload.agent_type,
        status="pending",
    )
    session.add(task)
    session.flush()
    AuditLogger(session).write(
        task_id=task.id,
        event_type="task.created",
        actor_type="user",
        actor_id=payload.user_id,
        payload={
            "title": task.title,
            "user_request": task.user_request,
            "agent_type": task.agent_type,
        },
    )
    session.commit()
    session.refresh(task)
    return task


@router.post("/run", response_model=TaskRunResponse)
def run_task(payload: TaskRunRequest, session: Session = Depends(get_session)) -> TaskRunResponse:
    task = AgentTask(
        user_id=payload.user_id,
        title=payload.title or "Agent Sentinel demo task",
        user_request=payload.user_request,
        agent_type=payload.agent_type,
        status="pending",
    )
    session.add(task)
    session.flush()
    AuditLogger(session).write(
        task_id=task.id,
        event_type="task.created",
        actor_type="user",
        actor_id=payload.user_id,
        payload={
            "title": task.title,
            "user_request": task.user_request,
            "agent_type": task.agent_type,
        },
    )
    plan, tool_requests = AgentPlanner().create_plan(
        session=session,
        task_id=task.id,
        user_request=payload.user_request,
    )
    tool_results, pending_approvals = AgentExecutor().execute_plan(
        session=session,
        task=task,
        tool_requests=tool_requests,
    )
    session.commit()
    return TaskRunResponse(
        task_id=task.id,
        status=task.status,
        plan=plan.summary,
        plan_steps=plan.steps_json,
        tool_results=tool_results,
        pending_approvals=pending_approvals,
    )


@router.get("", response_model=list[TaskRead])
def list_tasks(session: Session = Depends(get_session)) -> list[AgentTask]:
    return list(session.scalars(select(AgentTask).order_by(AgentTask.created_at.desc())))


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: str, session: Session = Depends(get_session)) -> AgentTask:
    task = session.get(AgentTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
