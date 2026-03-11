from sqlalchemy.orm import Session
from app.models.click_event import ClickEvent


def create_click_event(
    db: Session,
    link_id,
    ip_address: str | None,
    country: str | None,
    city: str | None,
    timezone: str | None,
    device: str | None,
    device_brand: str | None,
    device_model: str | None,
    browser: str | None,
    referrer: str | None,
) -> ClickEvent:
    event = ClickEvent(
        link_id=link_id,
        ip_address=ip_address,
        country=country,
        city=city,
        timezone=timezone,
        device=device,
        device_brand=device_brand,
        device_model=device_model,
        browser=browser,
        referrer=referrer,
    )
    db.add(event)
    db.commit()
    return event


def get_clicks_for_link(db: Session, link_id, since=None) -> list[ClickEvent]:
    q = db.query(ClickEvent).filter(ClickEvent.link_id == link_id)
    if since:
        q = q.filter(ClickEvent.clicked_at >= since)
    return q.all()
