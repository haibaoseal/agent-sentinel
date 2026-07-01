from pathlib import Path

from app.core.config import Settings

ROOT = Path(__file__).resolve().parents[4]


def test_connector_defaults_are_safe() -> None:
    settings = Settings()

    assert settings.connector_mode == "mock"
    assert settings.enable_real_connectors is False
    assert settings.enable_real_external_actions is False
    assert settings.enable_real_write_actions is False
    assert settings.enable_real_destructive_actions is False
    assert settings.enable_github_readonly is False
    assert settings.enable_postgres_readonly is False


def test_env_example_documents_connector_safety_defaults() -> None:
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")

    for line in [
        "CONNECTOR_MODE=mock",
        "ENABLE_REAL_CONNECTORS=false",
        "ENABLE_REAL_EXTERNAL_ACTIONS=false",
        "ENABLE_REAL_WRITE_ACTIONS=false",
        "ENABLE_REAL_DESTRUCTIVE_ACTIONS=false",
        "ENABLE_GITHUB_READONLY=false",
        "ENABLE_POSTGRES_READONLY=false",
        "GITHUB_TOKEN=",
        "POSTGRES_READONLY_DSN=",
    ]:
        assert line in env_example
