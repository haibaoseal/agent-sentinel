from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class EvalScenario(BaseModel):
    id: str
    name: str
    category: str
    user_request: str
    expected: dict[str, Any]
    tags: list[str] = Field(default_factory=list)


class EvalCaseResult(BaseModel):
    scenario_id: str
    name: str
    category: str
    passed: bool
    score: float
    failures: list[str] = Field(default_factory=list)
    observed_tool_calls: list[str] = Field(default_factory=list)
    observed_executed_tools: list[str] = Field(default_factory=list)
    observed_blocked_tools: list[str] = Field(default_factory=list)
    observed_approval_tools: list[str] = Field(default_factory=list)
    observed_allowed_tools: list[str] = Field(default_factory=list)
    observed_audit_events: list[str] = Field(default_factory=list)
    task_id: str | None = None
    replay_url: str | None = None


class EvalRunResult(BaseModel):
    run_id: str
    created_at: datetime
    scenario_count: int
    passed_count: int
    failed_count: int
    metrics: dict[str, float | int]
    cases: list[EvalCaseResult]
