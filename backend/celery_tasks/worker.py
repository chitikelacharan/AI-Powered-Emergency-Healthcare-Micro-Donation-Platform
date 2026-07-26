"""
LifeLink India — Celery Worker Configuration
=============================================
Background task queue for:
  - AI document processing
  - Email notifications
  - Receipt generation
  - Analytics computation
  - Emergency broadcasts
"""

from celery import Celery
from celery.utils.log import get_task_logger
from app.core.config import settings

logger = get_task_logger(__name__)

# ─── Celery App ───────────────────────────────────────────
celery_app = Celery(
    "lifelink_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "celery_tasks.tasks.ai_tasks",
        "celery_tasks.tasks.notification_tasks",
        "celery_tasks.tasks.analytics_tasks",
    ],
)

# ─── Configuration ────────────────────────────────────────
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # Retry configuration
    task_max_retries=3,
    task_default_retry_delay=60,
)

# ─── Scheduled Tasks (Celery Beat) ────────────────────────
celery_app.conf.beat_schedule = {
    # Compute analytics every hour
    "compute-hourly-analytics": {
        "task": "celery_tasks.tasks.analytics_tasks.compute_analytics",
        "schedule": 3600.0,  # Every hour
    },
    # Check for expired campaigns every 6 hours
    "check-expired-campaigns": {
        "task": "celery_tasks.tasks.ai_tasks.expire_campaigns",
        "schedule": 21600.0,
    },
    # Clean up temp files daily
    "cleanup-temp-files": {
        "task": "celery_tasks.tasks.analytics_tasks.cleanup_temp_files",
        "schedule": 86400.0,
    },
}


# ─── Alias ────────────────────────────────────────────────
worker = celery_app
