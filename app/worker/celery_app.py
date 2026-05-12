from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "todo_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "process-expired-tasks": {
            "task": "app.worker.tasks.process_expired_tasks",
            "schedule": crontab(minute=f"*/{settings.cleanup_interval_minutes}"),
        },
    },
)
