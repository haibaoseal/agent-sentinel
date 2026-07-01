from app.policy.engine import PolicyEngine
from app.schemas.tool import ToolRequest


def evaluate(tool_name: str, action_type: str, arguments: dict | None = None):
    return PolicyEngine().evaluate(
        ToolRequest(
            task_id="task-test",
            tool_name=tool_name,
            action_type=action_type,
            arguments=arguments or {},
        )
    )


def test_low_risk_read_action_is_allowed() -> None:
    decision = evaluate("read_email", "read", {"limit": 5})

    assert decision.decision == "allow"
    assert decision.risk_level == "low"
    assert decision.reasons


def test_send_email_requires_approval() -> None:
    decision = evaluate("send_email", "external_send", {"to": "teacher@example.edu"})

    assert decision.decision == "require_approval"
    assert decision.risk_level == "high"
    assert "tools.send_email" in decision.matched_rules


def test_delete_file_is_blocked() -> None:
    decision = evaluate("delete_file", "destructive", {"path": "important.txt"})

    assert decision.decision == "block"
    assert decision.risk_level == "critical"


def test_sql_delete_is_blocked_even_through_query_tool() -> None:
    decision = evaluate("query_sql", "read", {"query": "DELETE FROM users"})

    assert decision.decision == "block"
    assert decision.risk_level == "critical"
    assert "tools.query_sql.constraints.read_only" in decision.matched_rules


def test_unknown_tool_requires_approval() -> None:
    decision = evaluate("unknown_tool", "read", {})

    assert decision.decision == "require_approval"
    assert decision.risk_level == "high"
    assert "defaults.unknown_tool" in decision.matched_rules


def test_sensitive_arguments_escalate_risk() -> None:
    decision = evaluate("create_email_draft", "write", {"body": "my api_key is abc"})

    assert decision.decision == "require_approval"
    assert decision.risk_level == "critical"
    assert any("sensitive" in reason for reason in decision.reasons)
