import pytest
from app.connectors.errors import ConnectorCapabilityError
from app.connectors.github.readonly import GitHubReadOnlyConnector
from app.core.config import Settings


def test_github_readonly_connector_uses_mock_fallback_by_default() -> None:
    connector = GitHubReadOnlyConnector(Settings())

    result = connector.execute("github_list_issues", {})

    assert result["source"] == "mock_fallback"
    assert result["connector_mode"] == "mock"
    assert result["issues"]


def test_github_readonly_connector_can_report_real_readonly_without_token() -> None:
    connector = GitHubReadOnlyConnector(
        Settings(
            connector_mode="real_readonly",
            enable_real_connectors=True,
            enable_github_readonly=True,
            github_token=None,
        )
    )

    health = connector.health_check()

    assert health["mode"] == "real_readonly"
    assert health["status"] == "degraded"
    assert health["credential"] == "not configured"


def test_github_write_capability_is_disabled() -> None:
    connector = GitHubReadOnlyConnector(Settings())

    with pytest.raises(ConnectorCapabilityError):
        connector.execute("github_post_issue_comment", {"issue_number": 1, "body": "hello"})
