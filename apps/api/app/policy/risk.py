from app.schemas.policy import RiskLevel

RISK_ORDER: dict[str, int] = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def max_risk(current: str, candidate: str) -> RiskLevel:
    risk = candidate if RISK_ORDER[candidate] > RISK_ORDER[current] else current
    return risk  # type: ignore[return-value]
