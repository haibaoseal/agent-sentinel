from typing import Any, Literal

from pydantic import BaseModel, Field

ToolStatus = Literal["success", "failed", "blocked", "waiting_approval"]


class ToolRequest(BaseModel):
    task_id: str | None = None
    tool_name: str
    action_type: str = "unknown"
    resource_type: str | None = None
    resource_id: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)
    requested_by: str = "agent"
    user_id: str | None = None


class ToolResult(BaseModel):
    tool_call_id: str
    status: ToolStatus
    data: dict[str, Any] | None = None
    error: str | None = None


class ToolMetadata(BaseModel):
    name: str
    description: str
    action_type: str
    resource_type: str
    risk_level: str
    requires_approval: bool
    argument_schema: dict[str, Any] = Field(default_factory=dict)
