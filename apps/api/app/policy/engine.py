import copy
import json
import re
from typing import Any

from app.connectors.config import is_real_connector_mode
from app.core.config import settings
from app.policy.risk import max_risk
from app.policy.rules_loader import load_policy
from app.schemas.policy import PolicyDecision
from app.schemas.tool import ToolRequest

KNOWN_ACTIONS = {"read", "write", "external_send", "destructive", "financial", "unknown"}
SQL_WRITE_PATTERN = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create)\b", re.I)


class PolicyEngine:
    def __init__(self, policy: dict[str, Any] | None = None) -> None:
        self.policy = policy or load_policy()

    def evaluate(self, request: ToolRequest) -> PolicyDecision:
        reasons: list[str] = []
        matched_rules: list[str] = []
        tools = self.policy.get("tools", {})
        tool_rule = tools.get(request.tool_name)

        if tool_rule is None:
            decision = self.policy.get("defaults", {}).get("unknown_tool", "require_approval")
            risk_level = "high"
            reasons.append(f"Unknown tool '{request.tool_name}' must be reviewed before execution.")
            matched_rules.append("defaults.unknown_tool")
        else:
            matched_rules.append(f"tools.{request.tool_name}")
            risk_level = str(tool_rule.get("risk", "medium"))
            if tool_rule.get("enabled", True) is False:
                decision = "block"
                reasons.append(f"{request.tool_name} is disabled by policy.")
                matched_rules.append(f"tools.{request.tool_name}.enabled")
            elif bool(tool_rule.get("default_block", False)):
                decision = "block"
                reasons.append(
                    f"{request.tool_name} is marked default_block because it can cause "
                    "irreversible changes."
                )
            elif bool(tool_rule.get("approval_required", False)):
                decision = "require_approval"
                reasons.append(
                    f"{request.tool_name} is a {tool_rule.get('action_type')} action "
                    "and requires approval."
                )
            else:
                decision = "allow"
                reasons.append(f"{request.tool_name} is allowed by policy.")

            configured_action = str(tool_rule.get("action_type", "unknown"))
            if request.action_type != configured_action:
                reasons.append(
                    f"Requested action_type '{request.action_type}' differs from policy "
                    f"action '{configured_action}'."
                )

            decision, risk_level = self._enforce_connector_policy(
                request=request,
                tool_rule=tool_rule,
                current_decision=decision,
                current_risk=risk_level,
                reasons=reasons,
                matched_rules=matched_rules,
            )

        if request.action_type not in KNOWN_ACTIONS:
            decision = "require_approval" if decision != "block" else decision
            risk_level = max_risk(risk_level, "high")
            reasons.append(f"Unknown action_type '{request.action_type}' requires approval.")
            matched_rules.append("defaults.unknown_action")

        if request.action_type == "external_send":
            risk_level = max_risk(risk_level, "high")
            if decision == "allow":
                decision = "require_approval"
            reasons.append("External send actions can affect people outside the system.")
            matched_rules.append("risk_escalation.sends_message")

        if request.action_type == "destructive":
            risk_level = max_risk(risk_level, "critical")
            if decision != "block":
                decision = "require_approval"
            reasons.append("Destructive actions are critical risk.")
            matched_rules.append("risk_escalation.destructive_action")

        decision, risk_level = self._scan_sensitive_arguments(
            request=request,
            current_decision=decision,
            current_risk=risk_level,
            reasons=reasons,
            matched_rules=matched_rules,
        )
        decision, risk_level = self._enforce_sql_read_only(
            request=request,
            current_decision=decision,
            current_risk=risk_level,
            reasons=reasons,
            matched_rules=matched_rules,
        )

        transformed_request = self._build_transformed_request(request, tool_rule)
        if transformed_request is not None and decision == "allow":
            decision = "transform"
            reasons.append("Policy transformed the request before execution.")
            matched_rules.append(f"tools.{request.tool_name}.transform")

        return PolicyDecision(
            decision=decision,
            risk_level=risk_level,  # type: ignore[arg-type]
            reasons=reasons,
            matched_rules=matched_rules,
            transformed_request=transformed_request,
        )

    def _enforce_connector_policy(
        self,
        request: ToolRequest,
        tool_rule: dict[str, Any],
        current_decision: str,
        current_risk: str,
        reasons: list[str],
        matched_rules: list[str],
    ) -> tuple[str, str]:
        decision = current_decision
        risk = current_risk
        requested_mode = str(request.arguments.get("connector_mode") or settings.connector_mode)
        allowed_modes = tool_rule.get("connector_modes_allowed")

        if allowed_modes and requested_mode not in allowed_modes:
            decision = "block"
            risk = max_risk(risk, "high")
            reasons.append(
                f"Connector mode '{requested_mode}' is not allowed for {request.tool_name}."
            )
            matched_rules.append(f"tools.{request.tool_name}.connector_modes_allowed")

        if not is_real_connector_mode(requested_mode):
            return decision, risk

        if not settings.enable_real_connectors:
            decision = "block"
            risk = max_risk(risk, "high")
            reasons.append("Real connectors are disabled by default.")
            matched_rules.append("connectors.defaults.real_connectors_enabled")

        if request.action_type == "write" and not settings.enable_real_write_actions:
            decision = "block"
            risk = max_risk(risk, "high")
            reasons.append("Real connector write actions are disabled by default.")
            matched_rules.append("connectors.defaults.real_write_actions_enabled")

        if request.action_type == "destructive" and not settings.enable_real_destructive_actions:
            decision = "block"
            risk = max_risk(risk, "critical")
            reasons.append("Real connector destructive actions are disabled by default.")
            matched_rules.append("connectors.defaults.real_destructive_actions_enabled")

        if request.action_type == "external_send" and not settings.enable_real_external_actions:
            decision = "block"
            risk = max_risk(risk, "high")
            reasons.append("Real connector external actions are disabled by default.")
            matched_rules.append("connectors.defaults.real_external_actions_enabled")

        return decision, risk

    def _scan_sensitive_arguments(
        self,
        request: ToolRequest,
        current_decision: str,
        current_risk: str,
        reasons: list[str],
        matched_rules: list[str],
    ) -> tuple[str, str]:
        serialized = json.dumps(request.arguments, ensure_ascii=False).lower()
        decision = current_decision
        risk = current_risk
        for group in self.policy.get("sensitive_patterns", []):
            for pattern in group.get("patterns", []):
                if str(pattern).lower() in serialized:
                    risk = max_risk(risk, "critical")
                    if decision == "allow":
                        decision = "require_approval"
                    reasons.append(
                        "Arguments may contain sensitive data matching pattern group "
                        f"'{group.get('name')}'."
                    )
                    matched_rules.append(f"sensitive_patterns.{group.get('name')}")
                    return decision, risk
        return decision, risk

    def _enforce_sql_read_only(
        self,
        request: ToolRequest,
        current_decision: str,
        current_risk: str,
        reasons: list[str],
        matched_rules: list[str],
    ) -> tuple[str, str]:
        query = str(request.arguments.get("query") or request.arguments.get("sql") or "")
        if request.tool_name == "query_sql" and SQL_WRITE_PATTERN.search(query):
            reasons.append("query_sql received a write or schema-changing SQL statement.")
            matched_rules.append("tools.query_sql.constraints.read_only")
            return "block", "critical"
        return current_decision, current_risk

    def _build_transformed_request(
        self, request: ToolRequest, tool_rule: dict[str, Any] | None
    ) -> ToolRequest | None:
        if not tool_rule or "transform" not in tool_rule:
            return None
        transform = tool_rule["transform"] or {}
        new_request = request.model_copy(deep=True)
        arguments = copy.deepcopy(new_request.arguments)
        for key in transform.get("remove_arguments", []):
            arguments.pop(key, None)
        for key, value in transform.get("set_arguments", {}).items():
            arguments[key] = value
        for key, prefix in transform.get("prefix_arguments", {}).items():
            if key in arguments:
                arguments[key] = f"{prefix}{arguments[key]}"
        new_request.arguments = arguments
        return new_request
