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

    # Use only endpoints and credentials supplied by the publisher or an authorized partner.
    feed_4zida_url: str = ""
    feed_4zida_api_key: str = ""
    feed_nekretnine_url: str = ""
    feed_nekretnine_api_key: str = ""
    feed_halooglasi_url: str = ""
    feed_halooglasi_api_key: str = ""
    feed_cityexpert_url: str = ""
    feed_cityexpert_api_key: str = ""
    feed_sasomange_url: str = ""
    feed_sasomange_api_key: str = ""

    scrape_4zida_urls: str = ""
    scrape_nekretnine_urls: str = ""
    scrape_halooglasi_urls: str = ""
    scrape_cityexpert_urls: str = ""
    scrape_sasomange_urls: str = ""

    translation_provider: str = "local"
    translation_api_key: str = ""
    translation_model: str = "gpt-4o-mini"
    translation_base_url: str = "https://api.openai.com/v1"

    sentry_dsn: str = ""
    sentry_traces_sample_rate: float = 0.1

    def partner_feed(self, source_code: str) -> tuple[str | None, str | None]:
        """Return configured partner endpoint and key for a known source."""
        values = {
            "4zida": (self.feed_4zida_url, self.feed_4zida_api_key),
            "nekretnine": (self.feed_nekretnine_url, self.feed_nekretnine_api_key),
            "halooglasi": (self.feed_halooglasi_url, self.feed_halooglasi_api_key),
            "cityexpert": (self.feed_cityexpert_url, self.feed_cityexpert_api_key),
            "sasomange": (self.feed_sasomange_url, self.feed_sasomange_api_key),
        }
        url, key = values.get(source_code, ("", ""))
        return url.strip() or None, key.strip() or None

    def scrape_urls(self, source_code: str) -> list[str] | None:
        """Optional comma-separated public HTML listing pages for one source."""
        values = {
            "4zida": self.scrape_4zida_urls,
            "nekretnine": self.scrape_nekretnine_urls,
            "halooglasi": self.scrape_halooglasi_urls,
            "cityexpert": self.scrape_cityexpert_urls,
            "sasomange": self.scrape_sasomange_urls,
        }
        raw = values.get(source_code, "")
        urls = [part.strip() for part in raw.split(",") if part.strip()]
        return urls or None

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
