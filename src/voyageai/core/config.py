from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    app_env: str = "development"

    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    tavily_api_key: str = ""
    google_maps_api_key: str = ""
    serpapi_api_key: str = ""

    langsmith_api_key: str = ""
    langsmith_tracing: bool = False

    database_url: str = "sqlite:///./voyageai.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached application settings instance."""
    return Settings()
