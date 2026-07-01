from fastapi import APIRouter

from app.policy.engine import PolicyEngine
from app.policy.rules_loader import load_policy, read_policy_text
from app.schemas.policy import PolicyEvaluateResponse
from app.schemas.tool import ToolRequest

router = APIRouter()


@router.get("/default")
def get_default_policy() -> dict:
    return {"policy": load_policy(), "raw": read_policy_text()}


@router.post("/evaluate", response_model=PolicyEvaluateResponse)
def evaluate_policy(payload: ToolRequest) -> PolicyEvaluateResponse:
    return PolicyEvaluateResponse(decision=PolicyEngine().evaluate(payload))
