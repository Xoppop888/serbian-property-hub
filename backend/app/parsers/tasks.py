import asyncio
import logging

from sqlalchemy import select

from app.core.celery_app import celery_app
from app.core.config import get_settings
from app.db.models.sources import Source
from app.db.session import SyncSessionLocal
from app.parsers.ingest import ingest_source_listings
from app.parsers.registry import get_adapter

logger = logging.getLogger(__name__)


@celery_app.task(name="parsers.run_enabled_sources")  # type: ignore[misc]
def run_enabled_sources() -> dict[str, str]:
    results: dict[str, str] = {}
    settings = get_settings()
    with SyncSessionLocal() as session:
        enabled_sources = (
            session.execute(select(Source).where(Source.is_enabled.is_(True))).scalars().all()
        )

        for src in enabled_sources:
            feed_url, feed_key = settings.partner_feed(src.code)
            adapter = get_adapter(
                source_code=src.code,
                integration_mode=src.integration_mode,
                rate_limit_rpm=src.rate_limit_rpm,
                partner_feed_url=feed_url,
                partner_api_key=feed_key,
                scrape_urls=settings.scrape_urls(src.code),
            )
            if not adapter:
                results[src.code] = "skipped:no_adapter"
                continue
            try:
                items = asyncio.run(adapter.fetch_listings())
                job = ingest_source_listings(session, adapter, items)
                results[src.code] = f"ok:{job.items_created}:{job.items_updated}"
            except Exception as exc:
                logger.exception("Parser failed for source %s", src.code)
                results[src.code] = f"error:{exc}"
    return results
