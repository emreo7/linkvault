from datetime import datetime, timedelta
from app.workers.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.user import User
from app.models.link import Link
from app.models.click_event import ClickEvent


@celery_app.task
def send_weekly_digests():
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.is_active == True).all()

        for user in users:
            links = db.query(Link).filter(Link.owner_id == user.id).all()
            week_ago = datetime.utcnow() - timedelta(days=7)

            stats = []
            for link in links:
                count = (
                    db.query(ClickEvent)
                    .filter(ClickEvent.link_id == link.id)
                    .filter(ClickEvent.clicked_at >= week_ago)
                    .count()
                )
                stats.append({"slug": link.slug, "clicks": count, "url": link.target_url})

            if stats:
                from app.services.email import EmailService
                EmailService().send_digest(user.email, stats)
    finally:
        db.close()
