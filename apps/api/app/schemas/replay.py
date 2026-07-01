from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ReplayTimelineItem(BaseModel):
    event_id: str
    event_type: str
    actor_type: str
    actor_id: str | None = None
    created_at: datetime
    title: str
    summary: str
    risk_level: str | None = None
    tool_name: str | None = None
    policy_decision: str | None = None
    approval_status: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class ReplayRiskSummary(BaseModel):
    highest_risk: str | None = None
    tool_call_count: int = 0
    allowed_count: int = 0
    blocked_count: int = 0
    approval_required_count: int = 0
    executed_count: int = 0
    failed_count: int = 0


class TaskReplay(BaseModel):
    task_id: str
    task_status: str
    user_request: str
    created_at: datetime
    completed_at: datetime | None = None
    timeline: list[ReplayTimelineItem]
    risk_summary: ReplayRiskSummary
    warnings: list[str] = Field(default_factory=list)
    hash_chain_valid: bool
