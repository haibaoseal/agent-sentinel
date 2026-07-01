class AgentSentinelError(Exception):
    """Base domain exception."""


class ToolNotFoundError(AgentSentinelError):
    """Raised when a tool name is not registered."""


class ToolExecutionError(AgentSentinelError):
    """Raised when a mock tool cannot safely execute."""
