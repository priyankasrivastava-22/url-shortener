from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    shortCode: str
    shortUrl: str


class AnalyticsItem(BaseModel):
    shortCode: str
    originalUrl: str
    clicks: int
    createdAt: datetime

    class Config:
        from_attributes = True
