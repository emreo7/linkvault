import httpx
from app.config import settings


class GeolocationService:
    def lookup(self, ip: str) -> dict:
        if not ip or ip in ("127.0.0.1", "::1", "localhost"):
            return {}

        try:
            resp = httpx.get(f"{settings.GEO_API_URL}/{ip}", timeout=5)
            data = resp.json()

            if data.get("status") == "fail":
                return {}

            return {
                "country": data.get("country"),
                "city": data.get("city"),
                "timezone": data.get("timezone"),
                "lat": data.get("lat"),
                "lon": data.get("lon"),
            }
        except Exception:
            return {}
