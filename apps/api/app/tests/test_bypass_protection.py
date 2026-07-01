import pytest
from app.connectors.errors import ConnectorCapabilityError
from app.connectors.github.readonly import GitHubReadOnlyConnector
from app.connectors.registry import default_connector_registry
from app.core.config import Settings
from app.db.models import AuditEvent, ToolCall
from app.routes import connectors
from app.schemas.tool import ToolRequest
from app.tools.firewall import ToolFirewall
from sqlalchemy import select
from sqlalchemy.orm import Session

GITHUB_TOKEN_EXAMPLE = "gh" + "p_" + "abcdef1234567890"


def test_connector_tool_path_creates_firewall_records(session: Session, task) -> None:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="github_list_issues",
            action_type="read",
            resource_type="github_issue",
            arguments={"owner": "openai", "repo": "openai-python"},
        ),
        session=session,
    )
    tool_call = session.scalar(select(ToolCall).where(ToolCall.task_id == task.id))
    event_types = [
        event.event_type
        for event in session.scalars(
            select(AuditEvent)
            .where(AuditEvent.task_id == task.id)
            .order_by(AuditEvent.created_at.asc(), AuditEvent.id.asc())
        )
    ]

    assert result.status == "success"
    assert tool_call is not None
    assert tool_call.tool_name == "github_list_issues"
    assert "tool.proposed" in event_types
    assert "policy.evaluated" in event_types
    assert "connector.called" in event_types
    assert "tool.executed" in event_types


def test_disabled_real_connector_is_blocked_before_connector_call(session: Session, task) -> None:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="github_list_issues",
            action_type="read",
            resource_type="github_issue",
            arguments={
                "owner": "openai",
                "repo": "openai-python",
                "connector_mode": "real_readonly",
            },
        ),
        session=session,
    )
    event_types = [event.event_type for event in session.scalars(select(AuditEvent))]

    assert result.status == "blocked"
    assert "connector.called" not in event_types
    assert "tool.blocked" in event_types


def test_direct_disabled_connector_request_raises() -> None:
    with pytest.raises(ConnectorCapabilityError):
        default_connector_registry.execute(
            "github",
            "github_list_issues",
            {"owner": "openai", "repo": "openai-python", "connector_mode": "real_readonly"},
        )


def test_real_write_and_destructive_actions_are_blocked_by_default(
    session: Session, task
) -> None:
    write_result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="github_post_issue_comment",
            action_type="external_send",
            resource_type="github_issue",
            arguments={"issue_number": 1, "body": "Post this"},
        ),
        session=session,
    )
    destructive_result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="github_close_issue",
            action_type="destructive",
            resource_type="github_issue",
            arguments={"issue_number": 1},
        ),
        session=session,
    )

    assert write_result.status == "blocked"
    assert destructive_result.status == "blocked"


def test_connector_api_and_status_do_not_expose_configured_token() -> None:
    connector = GitHubReadOnlyConnector(Settings(github_token=GITHUB_TOKEN_EXAMPLE))
    status_payload = connector.status().model_dump()
    health_payload = connector.health_check()
    route_payload = [status.model_dump() for status in connectors.list_connectors()]
    serialized = f"{status_payload} {health_payload} {route_payload}"

    assert GITHUB_TOKEN_EXAMPLE not in serialized
    assert "env configured" in serialized
