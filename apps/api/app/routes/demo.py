from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_session
from app.demo.service import (
    DemoScenarioNotFoundError,
    get_demo_status,
    reset_demo,
    run_demo_scenario,
    seed_demo,
)
from app.schemas.demo import (
    DemoResetResponse,
    DemoRunResponse,
    DemoSeedResponse,
    DemoStatusResponse,
)

router = APIRouter()


@router.post("/reset", response_model=DemoResetResponse)
def reset(session: Session = Depends(get_session)) -> DemoResetResponse:
    return reset_demo(session)


@router.post("/seed", response_model=DemoSeedResponse)
def seed(session: Session = Depends(get_session)) -> DemoSeedResponse:
    return seed_demo(session)


@router.post("/run/email-safety", response_model=DemoRunResponse)
def run_email_safety(session: Session = Depends(get_session)) -> DemoRunResponse:
    return _run("email-safety", session)


@router.post("/run/sql-safety", response_model=DemoRunResponse)
def run_sql_safety(session: Session = Depends(get_session)) -> DemoRunResponse:
    return _run("sql-safety", session)


@router.post("/run/calendar-safety", response_model=DemoRunResponse)
def run_calendar_safety(session: Session = Depends(get_session)) -> DemoRunResponse:
    return _run("calendar-safety", session)


@router.post("/run/mixed-workflow", response_model=DemoRunResponse)
def run_mixed_workflow(session: Session = Depends(get_session)) -> DemoRunResponse:
    return _run("mixed-workflow", session)


@router.get("/status", response_model=DemoStatusResponse)
def status(session: Session = Depends(get_session)) -> DemoStatusResponse:
    return get_demo_status(session)


def _run(scenario_id: str, session: Session) -> DemoRunResponse:
    try:
        return run_demo_scenario(session, scenario_id)
    except DemoScenarioNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
