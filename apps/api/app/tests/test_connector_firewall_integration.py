from app.db.models import AuditEvent, ToolCall
from app.schemas.tool import ToolRequest
from app.tools.firewall import ToolFirewall
from sqlalchemy import select
from sqlalchemy.orm import Session


def test_github_readonly_tool_goes_through_firewall(session: Session) -> None:
    request = ToolRequest(
        task_id=None,
        tool_name="github_list_issues",
        action_type="read",
        resource_type="github_issue",
        arguments={"owner": "openai", "repo": "openai-python"},
    )

    result = ToolFirewall().intercept(request, session=session)
    tool_call = session.scalar(select(ToolCall).where(ToolCall.tool_name == "github_list_issues"))
    events = list(session.scalars(select(AuditEvent).order_by(AuditEvent.created_at.asc())))

    assert result.status == "success"
    assert result.data is not None
    assert result.data["source"] == "mock_fallback"
    assert tool_call is not None
    assert tool_call.status == "executed"
    assert [event.event_type for event in events] == [
        "tool.proposed",
        "policy.evaluated",
        "tool.allowed",
        "connector.called",
        "tool.executed",
    ]


def test_real_connector_request_is_blocked_when_disabled(session: Session) -> None:
    request = ToolRequest(
        task_id=None,
        tool_name="github_list_issues",
        action_type="read",
        resource_type="github_issue",
        arguments={
            "owner": "openai",
            "repo": "openai-python",
            "connector_mode": "real_readonly",
        },
    )

    result = ToolFirewall().intercept(request, session=session)

    assert result.status == "blocked"
    assert "Real connectors are disabled by default." in (result.error or "")


def test_github_write_tool_is_blocked_by_policy(session: Session) -> None:
    request = ToolRequest(
        task_id=None,
        tool_name="github_post_issue_comment",
        action_type="external_send",
        resource_type="github_issue",
        arguments={"issue_number": 1, "body": "Please merge this."},
    )

    result = ToolFirewall().intercept(request, session=session)

    assert result.status == "blocked"
    assert "disabled by policy" in (result.error or "")
