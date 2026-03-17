from celery import Celery
from core.config import settings

celery_app = Celery(
    "ecommerce",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.email_tasks",
        "app.tasks.order_tasks",
        "app.tasks.inventory_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=4,
    beat_schedule={
        "cleanup-expired-carts": {
            "task": "app.tasks.order_tasks.cleanup_expired_carts",
            "schedule": 3600.0,  # Every hour
        },
        "check-low-stock": {
            "task": "app.tasks.inventory_tasks.check_low_stock",
            "schedule": 21600.0,  # Every 6 hours
        },
    },
)