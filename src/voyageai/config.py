from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: str = "development"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    tavily_api_key: str | None = None

    langsmith_api_key: str | None = None
    langsmith_tracing: bool = False


settings = Settings()
