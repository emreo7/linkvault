from celery.schedules import crontab
from app.workers.celery_app import celery_app

celery_app.conf.beat_schedule = {
    "weekly-digests": {
        "task": "app.workers.tasks.digest_email.send_weekly_digests",
        "schedule": crontab(hour=8, minute=0, day_of_week="monday"),
    },
    "cleanup-expired-links": {
        "task": "app.workers.tasks.cleanup.cleanup_expired_links",
        "schedule": crontab(minute=0),  # every hour
    },
}
