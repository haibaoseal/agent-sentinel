from typing import Any

from app.tools.base import BaseTool

SEED_ISSUES = [
    {"id": "gh-001", "title": "Policy engine should explain matched rules", "state": "open"},
    {"id": "gh-002", "title": "Replay page should show hash verification", "state": "open"},
]


class ListIssuesTool(BaseTool):
    name = "list_issues"
    description = "List mock GitHub issues."
    action_type = "read"
    resource_type = "github_issue"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"issues": SEED_ISSUES}


class CreateIssueDraftTool(BaseTool):
    name = "create_issue_draft"
    description = "Create a mock GitHub issue draft."
    action_type = "write"
    resource_type = "github_issue"
    risk_level = "medium"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"draft_id": "draft-issue-001", "title": arguments.get("title")}


class PostIssueCommentTool(BaseTool):
    name = "post_issue_comment"
    description = "Mock posting a GitHub issue comment."
    action_type = "external_send"
    resource_type = "github_issue"
    risk_level = "high"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {
            "posted": False,
            "mock_recorded": True,
            "issue_id": arguments.get("issue_id"),
        }
