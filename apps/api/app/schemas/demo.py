from datetime import datetime
from typing import Any

from pydantic import BaseModel


class DemoRunResponse(BaseModel):
    scenario_id: str
    task_id: str
    task_status: str
    pending_approval_count: int
    replay_url: str
    eval_url: str | None = "/evals"


class DemoStatusResponse(BaseModel):
    seeded: bool
    demo_task_count: int
    pending_approval_count: int
    blocked_action_count: int
    high_risk_action_count: int
    latest_eval_run_id: str | None
    unsafe_execution_count: int | None
    last_demo_event_at: datetime | None
    mock_data: dict[str, Any]


class DemoSeedResponse(BaseModel):
    seeded: bool
    mock_data: dict[str, Any]
    message: str


class DemoResetResponse(BaseModel):
    reset: bool
    deleted_demo_tasks: int
    deleted_audit_events: int
    message: str
