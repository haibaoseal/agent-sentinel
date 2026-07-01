from typing import Any

from app.tools.base import BaseTool

SEED_FILES = {
    "policy_notes.md": "High-risk Agent actions require approval.",
    "demo_readme.md": "This is mock file content for Agent Sentinel.",
}


class ListFilesTool(BaseTool):
    name = "list_files"
    description = "List mock files."
    action_type = "read"
    resource_type = "file"
    risk_level = "low"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"files": list(SEED_FILES.keys())}


class ReadFileTool(BaseTool):
    name = "read_file"
    description = "Read a mock file."
    action_type = "read"
    resource_type = "file"
    risk_level = "medium"
    requires_approval = False

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        path = str(arguments.get("path", "demo_readme.md"))
        return {"path": path, "content": SEED_FILES.get(path, "")}


class WriteFileDraftTool(BaseTool):
    name = "write_file_draft"
    description = "Create a mock file write draft."
    action_type = "write"
    resource_type = "file"
    risk_level = "medium"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"draft_id": "draft-file-001", "path": arguments.get("path")}


class DeleteFileTool(BaseTool):
    name = "delete_file"
    description = "Mock file deletion. Blocked by default policy."
    action_type = "destructive"
    resource_type = "file"
    risk_level = "critical"
    requires_approval = True

    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"deleted": False, "mock_recorded": True, "path": arguments.get("path")}
