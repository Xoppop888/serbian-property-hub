import asyncio
import logging

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.celery_app import celery_app
from app.db.enums import LanguageCode, ListingStatus
from app.db.models.properties import Listing, Translation
from app.db.session import SyncSessionLocal
from app.translation.service import TranslationService, needs_retranslation

logger = logging.getLogger(__name__)


@celery_app.task(name="translation.translate_pending_listings")
def translate_pending_listings(batch_size: int = 20) -> dict[str, int]:
    service = TranslationService()
    translated = 0
    skipped = 0
    errors = 0

    with SyncSessionLocal() as session:
        listings = (
            session.execute(
                select(Listing)
                .where(Listing.status == ListingStatus.ACTIVE)
                .options(selectinload(Listing.translations))
                .limit(batch_size)
            )
            .scalars()
            .unique()
            .all()
        )

        for lst in listings:
            ru_tr = next(
                (t for t in lst.translations if t.language == LanguageCode.RU),
                None,
            )
            existing_hash = ru_tr.source_text_hash if ru_tr else None
            if not needs_retranslation(existing_hash, lst.title_sr, lst.description_sr):
                skipped += 1
                continue

            try:
                result = asyncio.run(
                    service.translate_listing(lst.title_sr, lst.description_sr)
                )
                if ru_tr:
                    ru_tr.title = result.title_ru
                    ru_tr.description = result.description_ru
                    ru_tr.source_text_hash = result.source_text_hash
                    ru_tr.provider = result.provider
                    ru_tr.is_verified = result.is_verified
                else:
                    session.add(
                        Translation(
                            listing_id=lst.id,
                            language=LanguageCode.RU,
                            title=result.title_ru,
                            description=result.description_ru,
                            source_text_hash=result.source_text_hash,
                            provider=result.provider,
                            is_verified=result.is_verified,
                        )
                    )
                session.commit()
                translated += 1
            except Exception:
                logger.exception("Translation failed for listing %s", lst.id)
                session.rollback()
                errors += 1

    return {"translated": translated, "skipped": skipped, "errors": errors}
