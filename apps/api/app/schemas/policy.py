from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.tool import ToolRequest

Decision = Literal["allow", "block", "require_approval", "transform"]
RiskLevel = Literal["low", "medium", "high", "critical"]


class PolicyDecision(BaseModel):
    decision: Decision
    risk_level: RiskLevel
    reasons: list[str] = Field(default_factory=list)
    matched_rules: list[str] = Field(default_factory=list)
    transformed_request: ToolRequest | None = None


class PolicyEvaluateResponse(BaseModel):
    decision: PolicyDecision
