from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional
from uuid import UUID
from app.models.link import LinkStatus


class LinkCreate(BaseModel):
    url: str
    custom_slug: Optional[str] = None
    expires_at: Optional[datetime] = None


class LinkUpdate(BaseModel):
    url: Optional[str] = None
    expires_at: Optional[datetime] = None


class LinkOut(BaseModel):
    id: UUID
    slug: str
    target_url: str
    status: LinkStatus
    expires_at: Optional[datetime]
    created_at: datetime
    click_count: int = 0

    model_config = {"from_attributes": True}
