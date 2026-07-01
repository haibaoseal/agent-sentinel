from abc import ABC, abstractmethod
from typing import Any, Literal

from pydantic import BaseModel, Field


class ConnectorCapability(BaseModel):
    name: str
    action_type: str
    risk_level: str
    read_only: bool
    requires_approval: bool
    enabled: bool


class ConnectorStatus(BaseModel):
    name: str
    mode: str
    enabled: bool
    read_only: bool
    write_enabled: bool
    destructive_enabled: bool
    external_actions_enabled: bool
    real_connector_enabled: bool
    credential_source: str
    supported_tools: list[str] = Field(default_factory=list)
    disabled_tools: list[str] = Field(default_factory=list)
    capabilities: list[ConnectorCapability] = Field(default_factory=list)
    safety_notes: list[str] = Field(default_factory=list)


class BaseConnector(ABC):
    name: str
    mode: Literal["mock", "real"]

    @abstractmethod
    def capabilities(self) -> list[ConnectorCapability]:
        """Return tool-level capabilities exposed by this connector."""

    @abstractmethod
    def health_check(self) -> dict[str, Any]:
        """Return secret-free connector health details."""

    @abstractmethod
    def status(self) -> ConnectorStatus:
        """Return secret-free connector configuration and capability status."""

    @abstractmethod
    def execute(self, capability_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Execute a connector capability behind a governed Tool."""
