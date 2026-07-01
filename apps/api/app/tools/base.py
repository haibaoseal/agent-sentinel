from abc import ABC, abstractmethod
from typing import Any

from app.schemas.tool import ToolMetadata


class BaseTool(ABC):
    name: str
    description: str
    action_type: str
    resource_type: str
    risk_level: str
    requires_approval: bool = False
    argument_schema: dict[str, Any] = {}

    def metadata(self) -> ToolMetadata:
        return ToolMetadata(
            name=self.name,
            description=self.description,
            action_type=self.action_type,
            resource_type=self.resource_type,
            risk_level=self.risk_level,
            requires_approval=self.requires_approval,
            argument_schema=self.argument_schema,
        )

    @abstractmethod
    def run(self, arguments: dict[str, Any]) -> dict[str, Any]:
        """Execute the mock tool and return JSON-serializable data."""
