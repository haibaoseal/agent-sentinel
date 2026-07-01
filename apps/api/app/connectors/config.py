from app.core.config import Settings, settings

REAL_CONNECTOR_MODES = {"real", "real_readonly", "real_write_approval_gated"}


def is_real_connector_mode(mode: str | None) -> bool:
    if mode is None:
        return False
    return mode in REAL_CONNECTOR_MODES or mode.startswith("real")


def secret_state(value: str | None) -> str:
    return "env configured" if value else "not configured"


def connector_settings() -> Settings:
    return settings
