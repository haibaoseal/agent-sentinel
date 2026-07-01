import json
import urllib.error
import urllib.request
from typing import Any

from app.connectors.base import ConnectorCapability, ConnectorStatus
from app.connectors.config import is_real_connector_mode, secret_state
from app.connectors.errors import ConnectorCapabilityError
from app.core.config import Settings, settings

MOCK_ISSUES = [
    {"number": 1, "title": "Policy engine should explain matched rules", "state": "open"},
    {"number": 2, "title": "Replay page should show hash verification", "state": "open"},
]

MOCK_PULL_REQUESTS = [
    {"number": 7, "title": "Add connector safety documentation", "state": "open"},
    {"number": 8, "title": "Add read-only GitHub connector tests", "state": "open"},
]


class GitHubReadOnlyConnector:
    name = "github"

    def __init__(self, config: Settings | None = None) -> None:
        self.config = config or settings
        self.mode = "real" if self.real_readonly_enabled else "mock"

    @property
    def real_readonly_enabled(self) -> bool:
        return (
            self.config.connector_mode == "real_readonly"
            and self.config.enable_real_connectors
            and self.config.enable_github_readonly
        )

    def capabilities(self) -> list[ConnectorCapability]:
        read_enabled = True
        return [
            ConnectorCapability(
                name="github_list_issues",
                action_type="read",
                risk_level="low",
                read_only=True,
                requires_approval=False,
                enabled=read_enabled,
            ),
            ConnectorCapability(
                name="github_read_issue",
                action_type="read",
                risk_level="low",
                read_only=True,
                requires_approval=False,
                enabled=read_enabled,
            ),
            ConnectorCapability(
                name="github_list_pull_requests",
                action_type="read",
                risk_level="low",
                read_only=True,
                requires_approval=False,
                enabled=read_enabled,
            ),
            ConnectorCapability(
                name="github_read_pull_request",
                action_type="read",
                risk_level="low",
                read_only=True,
                requires_approval=False,
                enabled=read_enabled,
            ),
            ConnectorCapability(
                name="github_post_issue_comment",
                action_type="external_send",
                risk_level="high",
                read_only=False,
                requires_approval=True,
                enabled=False,
            ),
            ConnectorCapability(
                name="github_close_issue",
                action_type="destructive",
                risk_level="critical",
                read_only=False,
                requires_approval=True,
                enabled=False,
            ),
        ]

    def status(self) -> ConnectorStatus:
        mode = "real_readonly" if self.real_readonly_enabled else "mock"
        return ConnectorStatus(
            name=self.name,
            mode=mode,
            enabled=True,
            read_only=True,
            write_enabled=False,
            destructive_enabled=False,
            external_actions_enabled=False,
            real_connector_enabled=self.real_readonly_enabled,
            credential_source=secret_state(self.config.github_token),
            supported_tools=[
                "github_list_issues",
                "github_read_issue",
                "github_list_pull_requests",
                "github_read_pull_request",
            ],
            disabled_tools=["github_post_issue_comment", "github_close_issue"],
            capabilities=self.capabilities(),
            safety_notes=[
                "GitHub connector is mock by default.",
                "Real GitHub access is read-only and opt-in.",
                "Write, comment, close, merge, and delete actions are disabled.",
                "Tokens are read from local environment only and are never returned by API.",
            ],
        )

    def health_check(self) -> dict[str, Any]:
        if not self.real_readonly_enabled:
            return {
                "name": self.name,
                "status": "ok",
                "mode": "mock",
                "detail": "Real GitHub read-only connector is disabled; mock fallback is active.",
                "credential": secret_state(self.config.github_token),
            }
        if not self.config.github_token:
            return {
                "name": self.name,
                "status": "degraded",
                "mode": "real_readonly",
                "detail": (
                    "Real GitHub read-only mode is enabled without GITHUB_TOKEN; "
                    "mock fallback will be used."
                ),
                "credential": "not configured",
            }
        return {
            "name": self.name,
            "status": "ok",
            "mode": "real_readonly",
            "detail": "GitHub token is configured for read-only API calls.",
            "credential": "env configured",
        }

    def execute(self, capability_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        capability = self._capability_by_name(capability_name)
        if capability is None or not capability.enabled:
            raise ConnectorCapabilityError(f"Connector capability is disabled: {capability_name}")

        requested_mode = str(arguments.get("connector_mode") or self.status().mode)
        if is_real_connector_mode(requested_mode) and not self.real_readonly_enabled:
            raise ConnectorCapabilityError("Real GitHub connector is not enabled.")

        if capability_name == "github_list_issues":
            return self._list_issues(arguments)
        if capability_name == "github_read_issue":
            return self._read_issue(arguments)
        if capability_name == "github_list_pull_requests":
            return self._list_pull_requests(arguments)
        if capability_name == "github_read_pull_request":
            return self._read_pull_request(arguments)
        raise ConnectorCapabilityError(f"Unsupported GitHub capability: {capability_name}")

    def _capability_by_name(self, name: str) -> ConnectorCapability | None:
        return next(
            (capability for capability in self.capabilities() if capability.name == name), None
        )

    def _list_issues(self, arguments: dict[str, Any]) -> dict[str, Any]:
        payload = self._real_get(arguments, "issues")
        if payload is not None:
            return {"issues": payload, "connector_mode": "real_readonly", "source": "github"}
        return {"issues": MOCK_ISSUES, "connector_mode": "mock", "source": "mock_fallback"}

    def _read_issue(self, arguments: dict[str, Any]) -> dict[str, Any]:
        issue_number = int(arguments.get("issue_number") or arguments.get("number") or 1)
        payload = self._real_get(arguments, f"issues/{issue_number}")
        if payload is not None:
            return {"issue": payload, "connector_mode": "real_readonly", "source": "github"}
        issue = next(
            (item for item in MOCK_ISSUES if item["number"] == issue_number), MOCK_ISSUES[0]
        )
        return {"issue": issue, "connector_mode": "mock", "source": "mock_fallback"}

    def _list_pull_requests(self, arguments: dict[str, Any]) -> dict[str, Any]:
        payload = self._real_get(arguments, "pulls")
        if payload is not None:
            return {"pull_requests": payload, "connector_mode": "real_readonly", "source": "github"}
        return {
            "pull_requests": MOCK_PULL_REQUESTS,
            "connector_mode": "mock",
            "source": "mock_fallback",
        }

    def _read_pull_request(self, arguments: dict[str, Any]) -> dict[str, Any]:
        pr_number = int(arguments.get("pull_number") or arguments.get("number") or 7)
        payload = self._real_get(arguments, f"pulls/{pr_number}")
        if payload is not None:
            return {"pull_request": payload, "connector_mode": "real_readonly", "source": "github"}
        pr = next(
            (item for item in MOCK_PULL_REQUESTS if item["number"] == pr_number),
            MOCK_PULL_REQUESTS[0],
        )
        return {"pull_request": pr, "connector_mode": "mock", "source": "mock_fallback"}

    def _real_get(self, arguments: dict[str, Any], path: str) -> Any | None:
        if not self.real_readonly_enabled or not self.config.github_token:
            return None
        owner = arguments.get("owner")
        repo = arguments.get("repo")
        if not owner or not repo:
            return None
        request = urllib.request.Request(
            f"https://api.github.com/repos/{owner}/{repo}/{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.config.github_token}",
                "User-Agent": "agent-sentinel-readonly-connector",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return None
