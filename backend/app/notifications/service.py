from datetime import UTC, datetime

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.db.enums import LanguageCode, NotificationType
from app.db.models.properties import Property
from app.db.models.user_actions import Favorite, Notification, SavedSearch
from app.db.models.users import User
from app.notifications.matcher import PropertySnapshot, SearchFilterSpec, matches_saved_search


def queue_notifications_for_new_property(session: Session, prop: Property) -> int:
    searches = session.execute(
        select(SavedSearch).where(SavedSearch.notify_enabled.is_(True))
    ).scalars().all()

    snapshot = PropertySnapshot(
        deal_type=prop.deal_type.value,
        property_type=prop.property_type.value,
        location_id=prop.location_id,
        price_eur=prop.price_eur,
        price_rsd=prop.price_rsd,
        area_sqm=prop.area_sqm,
        rooms=prop.rooms,
    )

    created = 0
    for srch in searches:
        spec = SearchFilterSpec(
            deal_type=srch.deal_type.value if srch.deal_type else None,
            property_type=srch.property_type.value if srch.property_type else None,
            location_id=srch.location_id,
            min_price=srch.min_price,
            max_price=srch.max_price,
            currency=srch.currency.value,
            min_area=srch.min_area,
            max_area=srch.max_area,
            rooms=srch.rooms,
        )
        if matches_saved_search(snapshot, spec):
            session.add(
                Notification(
                    user_id=srch.user_id,
                    property_id=prop.id,
                    saved_search_id=srch.id,
                    notification_type=NotificationType.NEW_LISTING,
                    title_sr=f"Novi oglas: {srch.name}",
                    title_ru=f"Новое объявление: {srch.name}",
                    message_sr=f"Pronađena je nova nekretnina za vašu pretragu '{srch.name}'.",
                    message_ru=f"Найден новый объект по вашему фильтру «{srch.name}».",
                )
            )
            created += 1

    session.commit()
    return created


def queue_price_drop_notifications(
    session: Session,
    prop: Property,
    old_price: str,
    new_price: str,
) -> int:
    favs = session.execute(
        select(Favorite).where(Favorite.property_id == prop.id)
    ).scalars().all()

    created = 0
    for fav in favs:
        session.add(
            Notification(
                user_id=fav.user_id,
                property_id=prop.id,
                notification_type=NotificationType.PRICE_DROP,
                title_sr="Sniženje cene",
                title_ru="Снижение цены",
                message_sr=f"Cena sačuvane nekretnine je promenjena: {old_price} → {new_price}.",
                message_ru=f"Цена сохранённого объекта изменилась: {old_price} → {new_price}.",
            )
        )
        created += 1
    session.commit()
    return created


async def dispatch_pending_notifications(session: Session, limit: int = 50) -> dict[str, int]:
    settings = get_settings()
    if not settings.telegram_bot_token:
        return {"sent": 0, "failed": 0, "skipped": 0}

    pending = (
        session.execute(
            select(Notification)
            .where(Notification.is_sent.is_(False))
            .limit(limit)
        )
        .scalars()
        .all()
    )

    sent = 0
    failed = 0
    skipped = 0
    api_url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"

    async with httpx.AsyncClient(timeout=15.0) as client:
        for notif in pending:
            user = (
                session.execute(
                    select(User)
                    .where(User.id == notif.user_id)
                    .options(selectinload(User.preferences))
                )
            ).scalar_one_or_none()
            if not user or not user.is_active or user.is_deleted:
                notif.is_sent = True
                skipped += 1
                continue

            if user.preferences and not user.preferences.notifications_enabled:
                notif.is_sent = True
                skipped += 1
                continue

            lang = user.preferences.language if user.preferences else LanguageCode.SR
            title = notif.title_ru if lang == LanguageCode.RU else notif.title_sr
            body = notif.message_ru if lang == LanguageCode.RU else notif.message_sr
            text = f"<b>{title}</b>\n{body}"

            try:
                resp = await client.post(
                    api_url,
                    json={"chat_id": user.telegram_id, "text": text, "parse_mode": "HTML"},
                )
                resp.raise_for_status()
                notif.is_sent = True
                notif.sent_at = datetime.now(UTC)
                sent += 1
            except Exception as exc:
                notif.error_message = str(exc)
                failed += 1

    session.commit()
    return {"sent": sent, "failed": failed, "skipped": skipped}
