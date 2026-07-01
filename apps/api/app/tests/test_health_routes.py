from app.routes import health
from sqlalchemy.orm import Session


def test_health_returns_service_version() -> None:
    payload = health.health()

    assert payload["status"] == "ok"
    assert payload["service"] == "agent-sentinel-api"
    assert payload["version"]


def test_deep_health_checks_runtime_dependencies(session: Session) -> None:
    payload = health.deep_health(session=session)

    assert payload["status"] == "ok"
    assert payload["checks"]["database"]["status"] == "ok"
    assert payload["checks"]["policy_loaded"]["status"] == "ok"
    assert payload["checks"]["tool_registry_loaded"]["tool_count"] >= 10
    assert payload["checks"]["demo_mode_enabled"]["enabled"] is True
    assert payload["checks"]["real_external_actions_disabled"]["enabled"] is False
    assert payload["checks"]["secrets_required"]["required"] is False
