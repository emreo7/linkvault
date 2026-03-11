from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class ClickerRow(BaseModel):
    ip_address: Optional[str]
    country: Optional[str]
    city: Optional[str]
    timezone: Optional[str]
    device: Optional[str]
    device_brand: Optional[str]
    device_model: Optional[str]
    referrer: Optional[str]
    timestamp: Optional[str]


class AnalyticsOut(BaseModel):
    total_clicks: int
    unique_ips: int
    top_countries: List[Dict[str, Any]]
    device_split: List[Dict[str, Any]]
    top_referrers: List[Dict[str, Any]]
    clicks_over_time: List[Dict[str, Any]]
    clickers: List[ClickerRow]
