from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Serbian Property Hub"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me"
    allowed_origins: str = "http://localhost:5173,http://localhost:80"
    mini_app_url: str = "https://your-domain.example.com"

    database_url: str = (
        "postgresql+asyncpg://sph_user:change-me-strong-db-password@postgres:5432/serbian_property_hub"
    )
    database_url_sync: str = (
        "postgresql+psycopg://sph_user:change-me-strong-db-password@postgres:5432/serbian_property_hub"
    )

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    telegram_bot_token: str = ""
    telegram_webhook_secret: str = ""
    telegram_admin_ids: str = ""

    translation_provider: str = "local"
    translation_api_key: str = ""
    translation_model: str = "gpt-4o-mini"
    translation_base_url: str = "https://api.openai.com/v1"

    sentry_dsn: str = ""
    sentry_traces_sample_rate: float = 0.1

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
