from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "serbian_property_hub",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.parsers.tasks",
        "app.translation.tasks",
        "app.notifications.tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Belgrade",
    enable_utc=True,
    task_track_started=True,
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "run-enabled-parsers-every-30-min": {
            "task": "parsers.run_enabled_sources",
            "schedule": crontab(minute="*/30"),
        },
        "translate-pending-every-10-min": {
            "task": "translation.translate_pending_listings",
            "schedule": crontab(minute="*/10"),
        },
        "dispatch-notifications-every-5-min": {
            "task": "notifications.dispatch_pending",
            "schedule": crontab(minute="*/5"),
        },
    },
)
