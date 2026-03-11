from datetime import datetime
from app.workers.celery_app import celery_app, redis_client
from app.db.session import SessionLocal
from app.models.link import Link, LinkStatus


@celery_app.task
def cleanup_expired_links():
    db = SessionLocal()
    try:
        now = datetime.utcnow()

        expired = (
            db.query(Link)
            .filter(Link.expires_at <= now)
            .filter(Link.status == LinkStatus.ACTIVE)
            .all()
        )

        for link in expired:
            link.status = LinkStatus.EXPIRED
            redis_client.delete(f"link:{link.slug}")

        db.commit()
    finally:
        db.close()
