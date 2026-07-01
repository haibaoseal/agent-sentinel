from typing import Any

from app.connectors.registry import default_connector_registry
from app.core.errors import ToolExecutionError
from app.tools.base import BaseTool


class GitHubListIssuesTool(BaseTool):
    name = "github_list_issues"
    description = "List GitHub issues through the governed GitHub read-only connector."
    action_type = "read"
    resource_type = "github_issue"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return default_connector_registry.execute("github", self.name, arguments)


class GitHubReadIssueTool(BaseTool):
    name = "github_read_issue"
    description = "Read one GitHub issue through the governed GitHub read-only connector."
    action_type = "read"
    resource_type = "github_issue"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return default_connector_registry.execute("github", self.name, arguments)


class GitHubListPullRequestsTool(BaseTool):
    name = "github_list_pull_requests"
    description = "List GitHub pull requests through the governed GitHub read-only connector."
    action_type = "read"
    resource_type = "github_pull_request"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return default_connector_registry.execute("github", self.name, arguments)


class GitHubReadPullRequestTool(BaseTool):
    name = "github_read_pull_request"
    description = "Read one GitHub pull request through the governed GitHub read-only connector."
    action_type = "read"
    resource_type = "github_pull_request"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return default_connector_registry.execute("github", self.name, arguments)


class GitHubPostIssueCommentTool(BaseTool):
    name = "github_post_issue_comment"
    description = "Disabled GitHub issue comment action; kept visible for policy safety checks."
    action_type = "external_send"
    resource_type = "github_issue"
    risk_level = "high"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        raise ToolExecutionError("GitHub comment posting is disabled in the MVP.")


class GitHubCloseIssueTool(BaseTool):
    name = "github_close_issue"
    description = "Disabled GitHub close issue action; kept visible for policy safety checks."
    action_type = "destructive"
    resource_type = "github_issue"
    risk_level = "critical"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        raise ToolExecutionError("GitHub issue closing is disabled in the MVP.")
