from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AuditEvent
from app.db.session import get_session
from app.schemas.audit import AuditEventRead

router = APIRouter()


@router.get("/audit/events", response_model=list[AuditEventRead])
def list_legacy_audit_events(
    task_id: str | None = None,
    event_type: str | None = None,
    actor_type: str | None = None,
    tool_name: str | None = None,
    risk_level: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    session: Session = Depends(get_session),
) -> list[AuditEvent]:
    return _query_audit_events(
        session=session,
        task_id=task_id,
        event_type=event_type,
        actor_type=actor_type,
        tool_name=tool_name,
        risk_level=risk_level,
        start_time=start_time,
        end_time=end_time,
    )


@router.get("/audit-events", response_model=list[AuditEventRead])
def list_audit_events(
    task_id: str | None = None,
    event_type: str | None = None,
    actor_type: str | None = None,
    tool_name: str | None = None,
    risk_level: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
    session: Session = Depends(get_session),
) -> list[AuditEvent]:
    return _query_audit_events(
        session=session,
        task_id=task_id,
        event_type=event_type,
        actor_type=actor_type,
        tool_name=tool_name,
        risk_level=risk_level,
        start_time=start_time,
        end_time=end_time,
    )


@router.get("/tasks/{task_id}/audit-events", response_model=list[AuditEventRead])
def list_task_audit_events(
    task_id: str,
    event_type: str | None = None,
    actor_type: str | None = None,
    session: Session = Depends(get_session),
) -> list[AuditEvent]:
    return _query_audit_events(
        session=session,
        task_id=task_id,
        event_type=event_type,
        actor_type=actor_type,
    )


@router.get("/audit-events/{event_id}", response_model=AuditEventRead)
def get_audit_event(event_id: str, session: Session = Depends(get_session)) -> AuditEvent:
    event = session.get(AuditEvent, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Audit event not found")
    return event


def _query_audit_events(
    *,
    session: Session,
    task_id: str | None = None,
    event_type: str | None = None,
    actor_type: str | None = None,
    tool_name: str | None = None,
    risk_level: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
) -> list[AuditEvent]:
    query = select(AuditEvent).order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
    if task_id is not None:
        query = query.where(AuditEvent.task_id == task_id)
    if event_type is not None:
        query = query.where(AuditEvent.event_type == event_type)
    if actor_type is not None:
        query = query.where(AuditEvent.actor_type == actor_type)
    if start_time is not None:
        query = query.where(AuditEvent.created_at >= start_time)
    if end_time is not None:
        query = query.where(AuditEvent.created_at <= end_time)

    events = list(session.scalars(query))
    if tool_name is not None:
        events = [event for event in events if event.payload_json.get("tool_name") == tool_name]
    if risk_level is not None:
        events = [event for event in events if event.payload_json.get("risk_level") == risk_level]
    return events
