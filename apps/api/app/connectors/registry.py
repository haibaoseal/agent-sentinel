from typing import Any

from app.connectors.base import ConnectorCapability, ConnectorStatus
from app.connectors.errors import ConnectorNotFoundError
from app.connectors.github.readonly import GitHubReadOnlyConnector
from app.core.config import Settings, settings


class ConnectorRegistry:
    def __init__(self, config: Settings | None = None) -> None:
        self.config = config or settings
        self._connectors = {
            "github": GitHubReadOnlyConnector(self.config),
        }

    def list_statuses(self) -> list[ConnectorStatus]:
        return [connector.status() for connector in self._connectors.values()]

    def get_status(self, name: str) -> ConnectorStatus:
        return self.get(name).status()

    def list_capabilities(self, name: str) -> list[ConnectorCapability]:
        return self.get(name).capabilities()

    def health(self) -> dict[str, Any]:
        checks = {name: connector.health_check() for name, connector in self._connectors.items()}
        status = "ok"
        if any(check.get("status") == "failed" for check in checks.values()):
            status = "failed"
        elif any(check.get("status") == "degraded" for check in checks.values()):
            status = "degraded"
        return {
            "status": status,
            "connector_mode": self.config.connector_mode,
            "real_connectors_enabled": self.config.enable_real_connectors,
            "write_enabled": self.config.enable_real_write_actions,
            "destructive_enabled": self.config.enable_real_destructive_actions,
            "external_actions_enabled": self.config.enable_real_external_actions,
            "checks": checks,
        }

    def execute(
        self, connector_name: str, capability_name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        connector = self.get(connector_name)
        return connector.execute(capability_name, arguments)

    def get(self, name: str):
        connector = self._connectors.get(name)
        if connector is None:
            raise ConnectorNotFoundError(f"Connector is not registered: {name}")
        return connector


default_connector_registry = ConnectorRegistry()
