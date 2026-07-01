from abc import ABC, abstractmethod

from app.schemas.tool import ToolRequest


class AgentRuntime(ABC):
    @abstractmethod
    def propose_tools(self, user_request: str, task_id: str) -> list[ToolRequest]:
        """Return proposed tool requests for a task."""
