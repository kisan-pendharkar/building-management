"""Celery application factory and beat schedule configuration."""

from celery import Celery
from celery.schedules import crontab

from app.config import settings

# ---------------------------------------------------------------------------
# Celery application
# ---------------------------------------------------------------------------

celery_app = Celery(
    "bms_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.email_tasks",
        "app.workers.maintenance_tasks",
    ],
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

celery_app.conf.update(
    task_serializer=settings.celery_task_serializer,
    result_serializer=settings.celery_result_serializer,
    accept_content=settings.celery_accept_content,
    timezone=settings.celery_timezone,
    enable_utc=True,
    # Retry settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    # Result expiry – keep results for 24 h
    result_expires=86400,
    # Task routes
    task_routes={
        "app.workers.email_tasks.*": {"queue": "email"},
        "app.workers.maintenance_tasks.*": {"queue": "maintenance"},
    },
    # Soft / hard time limits per task
    task_soft_time_limit=300,   # 5 minutes
    task_time_limit=600,        # 10 minutes
    # Worker concurrency (default 4 processes)
    worker_concurrency=4,
    worker_prefetch_multiplier=2,
)

# ---------------------------------------------------------------------------
# Beat schedule – periodic tasks
# ---------------------------------------------------------------------------

celery_app.conf.beat_schedule = {
    # Run every day at 09:00 IST
    "check-overdue-maintenance-daily": {
        "task": "app.workers.maintenance_tasks.check_overdue_maintenance",
        "schedule": crontab(hour=9, minute=0),
        "options": {"queue": "maintenance"},
    },
    # Optionally: weekly summary every Monday at 8am
    "weekly-maintenance-summary-monday": {
        "task": "app.workers.maintenance_tasks.check_overdue_maintenance",
        "schedule": crontab(hour=8, minute=0, day_of_week=1),
        "options": {"queue": "maintenance"},
    },
}
