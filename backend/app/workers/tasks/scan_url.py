from app.workers.celery_app import celery_app, redis_client
from app.db.session import SessionLocal
from app.models.link import Link, LinkStatus


@celery_app.task(bind=True, max_retries=3)
def scan_url_task(self, link_id: str):
    db = SessionLocal()
    try:
        link = db.query(Link).filter(Link.id == link_id).first()
        if not link:
            return

        from app.services.virustotal import VirusTotalService
        service = VirusTotalService()

        result = service.scan(link.target_url)

        if result.get("malicious", 0) > 0:
            link.status = LinkStatus.BLOCKED
        else:
            link.status = LinkStatus.ACTIVE
            # Warm Redis cache immediately after activation
            redis_client.setex(f"link:{link.slug}", 3600, link.target_url)

        db.commit()

    except Exception as exc:
        db.rollback()
        raise self.retry(exc=exc, countdown=60)

    finally:
        db.close()
