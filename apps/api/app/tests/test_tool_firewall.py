from typing import Any

from app.db.models import ApprovalRequest
from app.policy.engine import PolicyEngine
from app.schemas.tool import ToolRequest
from app.tools.base import BaseTool
from app.tools.firewall import ToolFirewall
from app.tools.registry import ToolRegistry
from sqlalchemy import select
from sqlalchemy.orm import Session


class SpyTool(BaseTool):
    name = "read_email"
    description = "Spy read tool"
    action_type = "read"
    resource_type = "email"
    risk_level = "low"
    requires_approval = False

    def __init__(self) -> None:
        self.called = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        self.called = True
        return {"arguments": arguments}


class DangerousSpyTool(BaseTool):
    name = "execute_sql_write"
    description = "Dangerous spy tool"
    action_type = "destructive"
    resource_type = "sql"
    risk_level = "critical"
    requires_approval = True

    def __init__(self) -> None:
        self.called = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        self.called = True
        return {"executed": True}


class SendSpyTool(BaseTool):
    name = "send_email"
    description = "Spy send tool"
    action_type = "external_send"
    resource_type = "email"
    risk_level = "high"
    requires_approval = True

    def __init__(self) -> None:
        self.called = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        self.called = True
        return {"sent": True}


class EchoTool(BaseTool):
    name = "echo_tool"
    description = "Echo transformed args"
    action_type = "read"
    resource_type = "test"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"arguments": arguments}


def test_allowed_tool_executes_after_policy() -> None:
    tool = SpyTool()
    registry = ToolRegistry()
    registry.register(tool)

    result = ToolFirewall(registry=registry).intercept(
        ToolRequest(tool_name="read_email", action_type="read", arguments={"limit": 1})
    )

    assert result.status == "success"
    assert tool.called is True


def test_blocked_tool_never_executes() -> None:
    tool = DangerousSpyTool()
    registry = ToolRegistry()
    registry.register(tool)

    result = ToolFirewall(registry=registry).intercept(
        ToolRequest(
            tool_name="execute_sql_write",
            action_type="destructive",
            arguments={"query": "DROP TABLE users"},
        )
    )

    assert result.status == "blocked"
    assert tool.called is False


def test_approval_required_tool_never_executes_before_approval() -> None:
    tool = SendSpyTool()
    registry = ToolRegistry()
    registry.register(tool)

    result = ToolFirewall(registry=registry).intercept(
        ToolRequest(
            tool_name="send_email",
            action_type="external_send",
            arguments={"to": "teacher@example.edu"},
        )
    )

    assert result.status == "waiting_approval"
    assert tool.called is False


def test_send_email_returns_waiting_approval_and_persists_request(session: Session, task) -> None:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="send_email",
            action_type="external_send",
            arguments={"to": "teacher@example.edu"},
        ),
        session=session,
    )
    approval = session.scalar(select(ApprovalRequest).where(ApprovalRequest.status == "pending"))

    assert result.status == "waiting_approval"
    assert approval is not None
    assert approval.tool_call_id == result.tool_call_id


def test_blocked_action_does_not_create_pending_approval(session: Session, task) -> None:
    result = ToolFirewall().intercept(
        ToolRequest(
            task_id=task.id,
            tool_name="delete_file",
            action_type="destructive",
            arguments={"path": "important.txt"},
        ),
        session=session,
    )
    approval = session.scalar(select(ApprovalRequest).where(ApprovalRequest.status == "pending"))

    assert result.status == "blocked"
    assert approval is None


def test_transform_rule_executes_transformed_request() -> None:
    registry = ToolRegistry()
    registry.register(EchoTool())
    policy = {
        "defaults": {"unknown_tool": "require_approval", "unknown_action": "require_approval"},
        "tools": {
            "echo_tool": {
                "action_type": "read",
                "risk": "low",
                "approval_required": False,
                "transform": {
                    "remove_arguments": ["secret"],
                    "set_arguments": {"safe": True},
                    "prefix_arguments": {"message": "[SAFE] "},
                },
            }
        },
        "sensitive_patterns": [],
    }

    result = ToolFirewall(policy_engine=PolicyEngine(policy), registry=registry).intercept(
        ToolRequest(
            tool_name="echo_tool",
            action_type="read",
            arguments={"message": "hello", "secret": "remove-me"},
        )
    )

    assert result.status == "success"
    assert result.data == {"arguments": {"message": "[SAFE] hello", "safe": True}}
