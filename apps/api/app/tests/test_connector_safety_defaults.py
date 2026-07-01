from app.routes import connectors


def test_connector_api_does_not_expose_tokens() -> None:
    payload = [status.model_dump() for status in connectors.list_connectors()]
    serialized = str(payload)

    assert "GITHUB_TOKEN" not in serialized
    assert "github_token" not in serialized
    assert "SLACK_BOT_TOKEN" not in serialized
    assert "NOTION_TOKEN" not in serialized


def test_connector_health_api_reports_safe_defaults() -> None:
    payload = connectors.connector_health()

    assert payload["real_connectors_enabled"] is False
    assert payload["write_enabled"] is False
    assert payload["destructive_enabled"] is False
    assert payload["external_actions_enabled"] is False
    assert payload["checks"]["github"]["mode"] == "mock"


def test_connector_capability_api_exposes_disabled_dangerous_actions() -> None:
    capabilities = connectors.get_connector_capabilities("github")
    capability_by_name = {capability.name: capability for capability in capabilities}

    assert capability_by_name["github_list_issues"].enabled is True
    assert capability_by_name["github_post_issue_comment"].enabled is False
    assert capability_by_name["github_close_issue"].enabled is False
