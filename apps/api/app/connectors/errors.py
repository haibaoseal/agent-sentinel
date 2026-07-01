from app.core.errors import AgentSentinelError


class ConnectorError(AgentSentinelError):
    """Base connector exception."""


class ConnectorNotFoundError(ConnectorError):
    """Raised when a connector is not registered."""


class ConnectorDisabledError(ConnectorError):
    """Raised when a real connector or capability is not enabled."""


class ConnectorCapabilityError(ConnectorError):
    """Raised when a connector capability is unavailable or unsafe."""
