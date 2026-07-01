import pytest
from app.connectors.errors import ConnectorCapabilityError
from app.connectors.registry import ConnectorRegistry
from app.core.config import Settings


def test_registry_lists_github_mock_connector_by_default() -> None:
    registry = ConnectorRegistry(Settings())
    status = registry.get_status("github")

    assert status.name == "github"
    assert status.mode == "mock"
    assert status.enabled is True
    assert status.real_connector_enabled is False
    assert status.read_only is True
    assert status.write_enabled is False
    assert status.destructive_enabled is False
    assert "github_post_issue_comment" in status.disabled_tools


def test_registry_health_does_not_require_real_credentials_by_default() -> None:
    registry = ConnectorRegistry(Settings())
    health = registry.health()

    assert health["status"] == "ok"
    assert health["connector_mode"] == "mock"
    assert health["real_connectors_enabled"] is False
    assert health["checks"]["github"]["credential"] in {"not configured", "env configured"}


def test_unenabled_real_connector_mode_cannot_execute() -> None:
    registry = ConnectorRegistry(Settings())

    with pytest.raises(ConnectorCapabilityError):
        registry.execute(
            "github",
            "github_list_issues",
            {"connector_mode": "real_readonly", "owner": "openai", "repo": "openai-python"},
        )


def test_read_only_connector_has_no_enabled_write_capability() -> None:
    registry = ConnectorRegistry(Settings())
    capabilities = registry.list_capabilities("github")
    risky_actions = {"write", "external_send", "destructive"}

    enabled_write_capabilities = [
        capability
        for capability in capabilities
        if capability.enabled and capability.action_type in risky_actions
    ]

    assert enabled_write_capabilities == []
