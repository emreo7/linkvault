import random
import string
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.link import Link, LinkStatus
from app.models.click_event import ClickEvent
from app.schemas.link import LinkCreate, LinkUpdate


def generate_slug(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def get_unique_slug(db: Session) -> str:
    while True:
        slug = generate_slug()
        if not db.query(Link).filter(Link.slug == slug).first():
            return slug


def get_link_by_slug(db: Session, slug: str) -> Link | None:
    return db.query(Link).filter(Link.slug == slug).first()


def get_links_for_user(db: Session, owner_id) -> list[Link]:
    links = db.query(Link).filter(Link.owner_id == owner_id).all()
    for link in links:
        link.click_count = (
            db.query(func.count(ClickEvent.id))
            .filter(ClickEvent.link_id == link.id)
            .scalar()
        )
    return links


def create_link(db: Session, payload: LinkCreate, owner_id) -> Link:
    slug = payload.custom_slug or get_unique_slug(db)

    if payload.custom_slug and get_link_by_slug(db, slug):
        return None  # caller handles 409

    link = Link(
        slug=slug,
        target_url=payload.url,
        owner_id=owner_id,
        expires_at=payload.expires_at,
        status=LinkStatus.PENDING,
    )
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def update_link(db: Session, link: Link, payload: LinkUpdate) -> Link:
    if payload.url is not None:
        link.target_url = payload.url
    if payload.expires_at is not None:
        link.expires_at = payload.expires_at
    db.commit()
    db.refresh(link)
    return link


def delete_link(db: Session, link: Link) -> None:
    db.delete(link)
    db.commit()
