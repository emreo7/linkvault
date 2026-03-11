import redis as redis_lib
from celery import Celery
from app.config import settings

celery_app = Celery(
    "linkvault",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.workers.tasks.scan_url",
        "app.workers.tasks.log_click",
        "app.workers.tasks.digest_email",
        "app.workers.tasks.cleanup",
    ],
)

celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]

# Shared Redis client for caching
redis_client = redis_lib.from_url(settings.REDIS_URL, decode_responses=True)
