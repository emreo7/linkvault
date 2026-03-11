import time
import httpx
from app.config import settings


class VirusTotalService:
    BASE = "https://www.virustotal.com/api/v3"

    def scan(self, url: str) -> dict:
        if not settings.VIRUSTOTAL_API_KEY:
            # No API key configured — default to safe
            return {"malicious": 0, "suspicious": 0, "harmless": 0}

        headers = {"x-apikey": settings.VIRUSTOTAL_API_KEY}

        # Step 1: Submit URL for scanning
        resp = httpx.post(
            f"{self.BASE}/urls",
            headers=headers,
            data={"url": url},
            timeout=15,
        )
        resp.raise_for_status()
        analysis_id = resp.json()["data"]["id"]

        # Step 2: Poll for results
        for _ in range(5):
            time.sleep(3)
            result = httpx.get(
                f"{self.BASE}/analyses/{analysis_id}",
                headers=headers,
                timeout=15,
            )
            result.raise_for_status()
            attrs = result.json()["data"]["attributes"]
            if attrs.get("status") == "completed":
                return attrs["stats"]

        # Timed out — default safe
        return {"malicious": 0, "suspicious": 0, "harmless": 0}
