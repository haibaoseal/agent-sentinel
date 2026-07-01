from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ApprovalRead(BaseModel):
    id: str
    tool_call_id: str
    task_id: str | None
    requested_by_agent: str
    status: str
    original_arguments_json: dict[str, Any]
    modified_arguments_json: dict[str, Any] | None
    risk_level: str
    risk_reasons_json: list[str]
    reviewer_id: str | None
    review_comment: str | None
    created_at: datetime
    reviewed_at: datetime | None

    model_config = {"from_attributes": True}


class ApprovalDecisionRequest(BaseModel):
    reviewer_id: str = "demo-reviewer"
    review_comment: str | None = None
    modified_arguments: dict[str, Any] | None = Field(default=None)


class ApprovalModifyRequest(BaseModel):
    reviewer_id: str = "demo-reviewer"
    comment: str | None = None
    modified_arguments: dict[str, Any]


class ApprovalActionRequest(BaseModel):
    reviewer_id: str = "demo-reviewer"
    comment: str | None = None


class ApprovalCardRead(BaseModel):
    approval_id: str
    task_id: str | None
    tool_call_id: str
    tool_name: str
    action_type: str
    risk_level: str
    risk_reasons: list[str]
    original_arguments: dict[str, Any]
    modified_arguments: dict[str, Any] | None
    status: str
    created_at: datetime
    reviewed_at: datetime | None
