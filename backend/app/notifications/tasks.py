import asyncio

from app.core.celery_app import celery_app
from app.db.session import SyncSessionLocal
from app.notifications.service import dispatch_pending_notifications


@celery_app.task(name="notifications.dispatch_pending")  # type: ignore[misc]
def dispatch_pending_task() -> dict[str, int]:
    with SyncSessionLocal() as session:
        return asyncio.run(dispatch_pending_notifications(session))
