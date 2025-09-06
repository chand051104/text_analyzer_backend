from celery import Celery

from app.core.config import settings

# Create Celery app
celery_app = Celery(
    "text_analyzer",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.text_processing"]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    result_expires=3600,  # Results expire after 1 hour
    task_routes={
        "app.tasks.text_processing.*": {"queue": "text_processing"},
    },
    task_default_queue="default",
    task_default_exchange="default",
    task_default_routing_key="default",
)
