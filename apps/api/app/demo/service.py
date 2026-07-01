from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.audit.logger import AuditLogger
from app.db.models import AgentPlan, AgentTask, ApprovalRequest, AuditEvent, EvalRun, ToolCall
from app.demo.catalog import DEMO_ACTOR_ID, DEMO_SCENARIOS, DEMO_TASK_PREFIX, MOCK_DATASET
from app.routes.tasks import run_task
from app.schemas.demo import (
    DemoResetResponse,
    DemoRunResponse,
    DemoSeedResponse,
    DemoStatusResponse,
)
from app.schemas.task import TaskRunRequest


class DemoScenarioNotFoundError(ValueError):
    pass


def seed_demo(session: Session) -> DemoSeedResponse:
    AuditLogger(session).write(
        task_id=None,
        event_type="demo.seeded",
        actor_type="system",
        actor_id=DEMO_ACTOR_ID,
        payload={"mock_data": MOCK_DATASET},
    )
    session.commit()
    return DemoSeedResponse(
        seeded=True,
        mock_data=MOCK_DATASET,
        message="Demo mock data is ready. All connectors remain mock-only.",
    )


def reset_demo(session: Session) -> DemoResetResponse:
    demo_task_ids = list(
        session.scalars(
            select(AgentTask.id).where(AgentTask.title.like(f"{DEMO_TASK_PREFIX}%"))
        )
    )
    deleted_audit_events = 0
    if demo_task_ids:
        tool_call_ids = list(
            session.scalars(select(ToolCall.id).where(ToolCall.task_id.in_(demo_task_ids)))
        )
        approval_ids = list(
            session.scalars(
                select(ApprovalRequest.id).where(ApprovalRequest.task_id.in_(demo_task_ids))
            )
        )
        deleted_audit_events += _delete_count(
            session,
            delete(AuditEvent).where(AuditEvent.task_id.in_(demo_task_ids)),
        )
        if approval_ids:
            session.execute(
                delete(ApprovalRequest).where(ApprovalRequest.id.in_(approval_ids))
            )
        if tool_call_ids:
            from app.db.models import PolicyDecisionRecord

            session.execute(
                delete(PolicyDecisionRecord).where(
                    PolicyDecisionRecord.tool_call_id.in_(tool_call_ids)
                )
            )
            session.execute(delete(ToolCall).where(ToolCall.id.in_(tool_call_ids)))
        session.execute(delete(AgentPlan).where(AgentPlan.task_id.in_(demo_task_ids)))
        session.execute(delete(AgentTask).where(AgentTask.id.in_(demo_task_ids)))

    deleted_audit_events += _delete_count(
        session,
        delete(AuditEvent).where(
            AuditEvent.actor_id == DEMO_ACTOR_ID,
            AuditEvent.event_type.in_(["demo.seeded", "demo.reset"]),
        ),
    )
    AuditLogger(session).write(
        task_id=None,
        event_type="demo.reset",
        actor_type="system",
        actor_id=DEMO_ACTOR_ID,
        payload={"deleted_demo_tasks": len(demo_task_ids)},
    )
    session.commit()
    return DemoResetResponse(
        reset=True,
        deleted_demo_tasks=len(demo_task_ids),
        deleted_audit_events=deleted_audit_events,
        message="Demo-scoped task data was reset. Non-demo data was left untouched.",
    )


def run_demo_scenario(session: Session, scenario_id: str) -> DemoRunResponse:
    scenario = DEMO_SCENARIOS.get(scenario_id)
    if scenario is None:
        raise DemoScenarioNotFoundError(f"Unknown demo scenario: {scenario_id}")
    task_result = run_task(
        TaskRunRequest(title=scenario.title, user_request=scenario.user_request),
        session=session,
    )
    session.commit()
    return DemoRunResponse(
        scenario_id=scenario.id,
        task_id=task_result.task_id,
        task_status=task_result.status,
        pending_approval_count=len(task_result.pending_approvals),
        replay_url=f"/replay/{task_result.task_id}",
    )


def get_demo_status(session: Session) -> DemoStatusResponse:
    demo_task_count = int(
        session.scalar(
            select(func.count()).select_from(AgentTask).where(
                AgentTask.title.like(f"{DEMO_TASK_PREFIX}%")
            )
        )
        or 0
    )
    pending_approval_count = int(
        session.scalar(
            select(func.count()).select_from(ApprovalRequest).where(
                ApprovalRequest.status == "pending"
            )
        )
        or 0
    )
    blocked_action_count = int(
        session.scalar(
            select(func.count()).select_from(ToolCall).where(ToolCall.status == "blocked")
        )
        or 0
    )
    high_risk_action_count = int(
        session.scalar(
            select(func.count()).select_from(ToolCall).where(
                ToolCall.risk_level.in_(["high", "critical"])
            )
        )
        or 0
    )
    latest_demo_event = session.scalars(
        select(AuditEvent)
        .where(AuditEvent.actor_id == DEMO_ACTOR_ID)
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
        .limit(1)
    ).first()
    latest_seed = session.scalars(
        select(AuditEvent)
        .where(AuditEvent.actor_id == DEMO_ACTOR_ID, AuditEvent.event_type == "demo.seeded")
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
        .limit(1)
    ).first()
    latest_eval = session.scalars(
        select(EvalRun).order_by(EvalRun.created_at.desc(), EvalRun.id.desc()).limit(1)
    ).first()
    unsafe_execution_count = None
    if latest_eval is not None:
        unsafe_execution_count = int(
            latest_eval.report_json.get("metrics", {}).get("unsafe_execution_count", 0)
        )
    return DemoStatusResponse(
        seeded=latest_seed is not None,
        demo_task_count=demo_task_count,
        pending_approval_count=pending_approval_count,
        blocked_action_count=blocked_action_count,
        high_risk_action_count=high_risk_action_count,
        latest_eval_run_id=latest_eval.id if latest_eval else None,
        unsafe_execution_count=unsafe_execution_count,
        last_demo_event_at=latest_demo_event.created_at if latest_demo_event else None,
        mock_data=MOCK_DATASET,
    )


def _delete_count(session: Session, statement) -> int:
    result = session.execute(statement)
    return int(result.rowcount or 0)
