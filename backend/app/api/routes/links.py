from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.crud.link import (
    get_link_by_slug,
    get_links_for_user,
    create_link,
    update_link,
    delete_link,
)
from app.schemas.link import LinkCreate, LinkUpdate, LinkOut
from app.models.user import User

router = APIRouter(prefix="/api/links", tags=["links"])


@router.post("", status_code=202)
def create(
    payload: LinkCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if payload.custom_slug and get_link_by_slug(db, payload.custom_slug):
        raise HTTPException(status_code=409, detail="Slug already taken")

    link = create_link(db, payload, owner_id=user.id)

    # Fire background scan task
    from app.workers.tasks.scan_url import scan_url_task
    scan_url_task.delay(str(link.id))

    return {"slug": link.slug, "status": link.status}


@router.get("", response_model=list[LinkOut])
def list_links(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_links_for_user(db, user.id)


@router.get("/{slug}", response_model=LinkOut)
def get_link(
    slug: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = get_link_by_slug(db, slug)
    if not link or str(link.owner_id) != str(user.id):
        raise HTTPException(status_code=404, detail="Link not found")
    from sqlalchemy import func
    from app.models.click_event import ClickEvent
    link.click_count = (
        db.query(func.count(ClickEvent.id)).filter(ClickEvent.link_id == link.id).scalar()
    )
    return link


@router.patch("/{slug}", response_model=LinkOut)
def update(
    slug: str,
    payload: LinkUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = get_link_by_slug(db, slug)
    if not link or str(link.owner_id) != str(user.id):
        raise HTTPException(status_code=404, detail="Link not found")
    return update_link(db, link, payload)


@router.delete("/{slug}", status_code=204)
def delete(
    slug: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = get_link_by_slug(db, slug)
    if not link or str(link.owner_id) != str(user.id):
        raise HTTPException(status_code=404, detail="Link not found")

    # Remove from Redis cache
    from app.workers.celery_app import redis_client
    redis_client.delete(f"link:{slug}")

    delete_link(db, link)
