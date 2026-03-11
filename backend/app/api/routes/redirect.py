from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.link import Link, LinkStatus

router = APIRouter(tags=["redirect"])



@router.get("/{slug}")
def redirect_to_url(slug: str, request: Request, db: Session = Depends(get_db)):
    from app.workers.celery_app import redis_client

    # 1. Check Redis cache first
    target_url = redis_client.get(f"link:{slug}")

    if not target_url:
        # 2. Cache miss — query Postgres
        link = (
            db.query(Link)
            .filter(Link.slug == slug, Link.status == LinkStatus.ACTIVE)
            .first()
        )

        if not link:
            raise HTTPException(status_code=404, detail="Link not found")

        # Check expiry
        if link.expires_at and link.expires_at < datetime.utcnow():
            link.status = LinkStatus.EXPIRED
            db.commit()
            raise HTTPException(status_code=410, detail="Link expired")

        target_url = link.target_url

        # 3. Warm the cache (1 hour TTL)
        redis_client.setex(f"link:{slug}", 3600, target_url)

    # 4. Log click asynchronously (fire and forget)
    forwarded_for = request.headers.get("x-forwarded-for")
    ip = forwarded_for.split(",")[0].strip() if forwarded_for else (request.client.host if request.client else None)
    from app.workers.tasks.log_click import log_click_task
    log_click_task.delay(
        slug=slug,
        ip=ip,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer"),
    )

    # 5. Redirect — user never waits for logging
    response = RedirectResponse(url=target_url, status_code=302)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response
