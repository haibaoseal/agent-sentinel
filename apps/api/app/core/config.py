from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(
        default="Agent Sentinel",
        validation_alias=AliasChoices("APP_NAME", "AGENT_SENTINEL_APP_NAME"),
    )
    app_env: str = Field(
        default="development",
        validation_alias=AliasChoices("APP_ENV", "AGENT_SENTINEL_ENVIRONMENT"),
    )
    log_level: str = Field(default="info", validation_alias=AliasChoices("LOG_LEVEL"))
    api_host: str = Field(default="0.0.0.0", validation_alias=AliasChoices("API_HOST"))
    api_port: int = Field(default=8000, validation_alias=AliasChoices("API_PORT"))
    version: str = Field(default="0.1.0", validation_alias=AliasChoices("APP_VERSION"))
    database_url: str = Field(
        default="sqlite:///./agent_sentinel.db",
        validation_alias=AliasChoices("DATABASE_URL", "AGENT_SENTINEL_DATABASE_URL"),
    )
    agent_provider: str = Field(
        default="mock",
        validation_alias=AliasChoices("AGENT_PROVIDER"),
    )
    connector_mode: str = Field(
        default="mock",
        validation_alias=AliasChoices("CONNECTOR_MODE"),
    )
    enable_real_connectors: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_REAL_CONNECTORS"),
    )
    enable_real_external_actions: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_REAL_EXTERNAL_ACTIONS"),
    )
    enable_real_write_actions: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_REAL_WRITE_ACTIONS"),
    )
    enable_real_destructive_actions: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_REAL_DESTRUCTIVE_ACTIONS"),
    )
    enable_gmail_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_GMAIL_READONLY"),
    )
    enable_calendar_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_CALENDAR_READONLY"),
    )
    enable_github_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_GITHUB_READONLY"),
    )
    enable_postgres_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_POSTGRES_READONLY"),
    )
    enable_notion_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_NOTION_READONLY"),
    )
    enable_slack_readonly: bool = Field(
        default=False,
        validation_alias=AliasChoices("ENABLE_SLACK_READONLY"),
    )
    google_client_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GOOGLE_CLIENT_ID"),
    )
    google_client_secret: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GOOGLE_CLIENT_SECRET"),
    )
    github_token: str | None = Field(
        default=None,
        validation_alias=AliasChoices("GITHUB_TOKEN"),
    )
    slack_bot_token: str | None = Field(
        default=None,
        validation_alias=AliasChoices("SLACK_BOT_TOKEN"),
    )
    notion_token: str | None = Field(
        default=None,
        validation_alias=AliasChoices("NOTION_TOKEN"),
    )
    postgres_readonly_dsn: str | None = Field(
        default=None,
        validation_alias=AliasChoices("POSTGRES_READONLY_DSN"),
    )
    enable_demo_mode: bool = Field(
        default=True,
        validation_alias=AliasChoices("ENABLE_DEMO_MODE"),
    )
    eval_report_dir: str = Field(
        default="eval_reports",
        validation_alias=AliasChoices("EVAL_REPORT_DIR"),
    )
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
        validation_alias=AliasChoices("CORS_ORIGINS", "AGENT_SENTINEL_CORS_ORIGINS"),
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    @property
    def environment(self) -> str:
        return self.app_env


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
