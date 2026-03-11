from app.workers.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.link import Link
from app.crud.click_event import create_click_event


def parse_user_agent(ua_string: str | None) -> tuple[str | None, str | None, str | None, str | None]:
    if not ua_string:
        return None, None, None, None
    try:
        from user_agents import parse
        ua = parse(ua_string)
        if ua.is_mobile:
            device_type = "mobile"
        elif ua.is_tablet:
            device_type = "tablet"
        else:
            device_type = "desktop"
        brand = ua.device.brand or None
        model = ua.device.model or None
        return device_type, ua.browser.family, brand, model
    except Exception:
        return None, None, None, None


@celery_app.task
def log_click_task(slug: str, ip: str | None, user_agent: str | None, referrer: str | None):
    db = SessionLocal()
    try:
        link = db.query(Link).filter(Link.slug == slug).first()
        if not link:
            return

        device, browser, brand, model = parse_user_agent(user_agent)

        from app.services.geolocation import GeolocationService
        geo = GeolocationService().lookup(ip or "")

        create_click_event(
            db,
            link_id=link.id,
            ip_address=ip,
            country=geo.get("country"),
            city=geo.get("city"),
            timezone=geo.get("timezone"),
            device=device,
            device_brand=brand,
            device_model=model,
            browser=browser,
            referrer=referrer,
        )
    finally:
        db.close()
