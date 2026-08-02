from datetime import datetime

from pydantic import BaseModel, HttpUrl, Field


class ShortenRequest(BaseModel):
    url: HttpUrl
    expiresInDays: int | None = Field(
        default=None, description="Optional: link auto-expires after this many days"
    )


class ShortenResponse(BaseModel):
    shortCode: str
    shortUrl: str
    expiresAt: datetime | None = None


class AnalyticsItem(BaseModel):
    shortCode: str
    originalUrl: str
    clicks: int
    createdAt: datetime
    expiresAt: datetime | None = None

    class Config:
        from_attributes = True
