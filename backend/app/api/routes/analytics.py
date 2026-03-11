from collections import Counter
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.crud.link import get_link_by_slug
from app.crud.click_event import get_clicks_for_link
from app.schemas.analytics import AnalyticsOut
from app.models.user import User

router = APIRouter(prefix="/api/links", tags=["analytics"])

RANGE_MAP = {
    "1d": timedelta(days=1),
    "7d": timedelta(days=7),
    "30d": timedelta(days=30),
    "90d": timedelta(days=90),
}


def aggregate_by(events, field: str, top: int = 0) -> list[dict]:
    values = [getattr(e, field) or "unknown" for e in events]
    counter = Counter(values)
    result = [{"name": k, "count": v} for k, v in counter.most_common(top or None)]
    return result


def clicks_by_day(events) -> list[dict]:
    counter: Counter = Counter()
    for e in events:
        day = e.clicked_at.strftime("%Y-%m-%d") if e.clicked_at else "unknown"
        counter[day] += 1
    return [{"date": d, "clicks": c} for d, c in sorted(counter.items())]


@router.get("/{slug}/analytics", response_model=AnalyticsOut)
def get_analytics(
    slug: str,
    range: str = "7d",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    link = get_link_by_slug(db, slug)
    if not link or str(link.owner_id) != str(user.id):
        raise HTTPException(status_code=404, detail="Link not found")

    delta = RANGE_MAP.get(range, timedelta(days=7))
    since = datetime.utcnow() - delta

    clicks = get_clicks_for_link(db, link.id, since=since)

    clickers = sorted(
        [
            {
                "ip_address": c.ip_address or "unknown",
                "country": c.country or "unknown",
                "city": c.city or "unknown",
                "timezone": c.timezone or "unknown",
                "device": c.device or "unknown",
                "device_brand": c.device_brand or "unknown",
                "device_model": c.device_model or "unknown",
                "referrer": c.referrer or "direct",
                "timestamp": c.clicked_at.strftime("%Y-%m-%d %H:%M:%S") if c.clicked_at else "unknown",
            }
            for c in clicks
        ],
        key=lambda x: x["ip_address"],
    )

    return {
        "total_clicks": len(clicks),
        "unique_ips": len({c.ip_address for c in clicks if c.ip_address}),
        "top_countries": aggregate_by(clicks, "country", top=5),
        "device_split": aggregate_by(clicks, "device"),
        "top_referrers": aggregate_by(clicks, "referrer", top=5),
        "clicks_over_time": clicks_by_day(clicks),
        "clickers": clickers,
    }
