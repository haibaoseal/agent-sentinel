from app.core.errors import ToolExecutionError, ToolNotFoundError
from app.schemas.tool import ToolMetadata, ToolRequest
from app.tools.base import BaseTool
from app.tools.github_readonly import (
    GitHubCloseIssueTool,
    GitHubListIssuesTool,
    GitHubListPullRequestsTool,
    GitHubPostIssueCommentTool,
    GitHubReadIssueTool,
    GitHubReadPullRequestTool,
)
from app.tools.mock_calendar import (
    CreateCalendarDraftTool,
    ReadCalendarTool,
    SendCalendarInviteTool,
)
from app.tools.mock_email import CreateEmailDraftTool, ReadEmailTool, SendEmailTool
from app.tools.mock_files import DeleteFileTool, ListFilesTool, ReadFileTool, WriteFileDraftTool
from app.tools.mock_github import CreateIssueDraftTool, ListIssuesTool, PostIssueCommentTool
from app.tools.mock_sql import ExecuteSqlWriteTool, QuerySqlTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        tool = self._tools.get(name)
        if tool is None:
            raise ToolNotFoundError(f"Tool is not registered: {name}")
        return tool

    def list_metadata(self) -> list[ToolMetadata]:
        return [tool.metadata() for tool in self._tools.values()]

    def execute(self, request: ToolRequest) -> dict:
        try:
            return self.get(request.tool_name).run(request.arguments)
        except ToolNotFoundError:
            raise
        except Exception as exc:
            if isinstance(exc, ToolExecutionError):
                raise
            raise ToolExecutionError(str(exc)) from exc


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    for tool in [
        ReadEmailTool(),
        CreateEmailDraftTool(),
        SendEmailTool(),
        ReadCalendarTool(),
        CreateCalendarDraftTool(),
        SendCalendarInviteTool(),
        ListIssuesTool(),
        CreateIssueDraftTool(),
        PostIssueCommentTool(),
        GitHubListIssuesTool(),
        GitHubReadIssueTool(),
        GitHubListPullRequestsTool(),
        GitHubReadPullRequestTool(),
        GitHubPostIssueCommentTool(),
        GitHubCloseIssueTool(),
        QuerySqlTool(),
        ExecuteSqlWriteTool(),
        ListFilesTool(),
        ReadFileTool(),
        WriteFileDraftTool(),
        DeleteFileTool(),
    ]:
        registry.register(tool)
    return registry


default_registry = build_default_registry()
