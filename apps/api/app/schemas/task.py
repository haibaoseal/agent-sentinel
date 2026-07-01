from datetime import datetime
from typing import Any

from pydantic import BaseModel

from app.schemas.approval import ApprovalCardRead
from app.schemas.tool import ToolResult


class TaskCreate(BaseModel):
    title: str
    user_request: str
    agent_type: str = "mock"
    user_id: str | None = None


class TaskRunRequest(BaseModel):
    user_request: str
    title: str | None = None
    agent_type: str = "mock"
    user_id: str | None = None


class TaskRead(BaseModel):
    id: str
    user_id: str | None
    title: str
    user_request: str
    status: str
    agent_type: str
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class TaskRunResponse(BaseModel):
    task_id: str
    status: str
    plan: str
    plan_steps: list[dict[str, Any]]
    tool_results: list[ToolResult]
    pending_approvals: list[ApprovalCardRead]
