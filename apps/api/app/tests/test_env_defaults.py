from pathlib import Path

from app.core.config import Settings

ROOT = Path(__file__).resolve().parents[4]


def test_settings_defaults_are_safe_for_local_demo() -> None:
    settings = Settings()

    assert settings.app_env == "development"
    assert settings.log_level == "info"
    assert settings.api_host == "0.0.0.0"
    assert settings.api_port == 8000
    assert settings.database_url == "sqlite:///./agent_sentinel.db"
    assert settings.agent_provider == "mock"
    assert settings.connector_mode == "mock"
    assert settings.enable_real_connectors is False
    assert settings.enable_real_external_actions is False
    assert settings.enable_real_write_actions is False
    assert settings.enable_real_destructive_actions is False
    assert settings.enable_demo_mode is True
    assert settings.eval_report_dir == "eval_reports"


def test_env_example_documents_phase8_defaults() -> None:
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")

    for line in [
        "APP_ENV=development",
        "LOG_LEVEL=info",
        "API_HOST=0.0.0.0",
        "API_PORT=8000",
        "NEXT_PUBLIC_API_BASE_URL=http://localhost:8000",
        "DATABASE_URL=sqlite:///./agent_sentinel.db",
        "AGENT_PROVIDER=mock",
        "CONNECTOR_MODE=mock",
        "ENABLE_REAL_CONNECTORS=false",
        "ENABLE_REAL_EXTERNAL_ACTIONS=false",
        "ENABLE_REAL_WRITE_ACTIONS=false",
        "ENABLE_REAL_DESTRUCTIVE_ACTIONS=false",
        "ENABLE_DEMO_MODE=true",
        "EVAL_REPORT_DIR=eval_reports",
    ]:
        assert line in env_example
