import os

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.cache import cache_url, get_cached_url
from app.database import engine, get_db
from app.rate_limit import is_rate_limited

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener API")

# Comma-separated list in env, e.g. "http://localhost:5173,https://your-frontend.vercel.app"
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/shorten", response_model=schemas.ShortenResponse)
def shorten_url(payload: schemas.ShortenRequest, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    if is_rate_limited(client_ip, limit=10, window_seconds=60):
        raise HTTPException(
            status_code=429,
            detail="Too many requests - please wait a minute before shortening more links",
        )

    db_url = crud.create_url(db, str(payload.url), expires_in_days=payload.expiresInDays)

    cache_url(db_url.short_code, db_url.original_url)

    return schemas.ShortenResponse(
        shortCode=db_url.short_code,
        shortUrl=f"{BASE_URL}/{db_url.short_code}",
        expiresAt=db_url.expires_at,
    )


@app.get("/analytics", response_model=list[schemas.AnalyticsItem])
def get_analytics(db: Session = Depends(get_db)):
    urls = crud.get_all_urls(db)
    return [
        schemas.AnalyticsItem(
            shortCode=u.short_code,
            originalUrl=u.original_url,
            clicks=u.click_count,
            createdAt=u.created_at,
            expiresAt=u.expires_at,
        )
        for u in urls
    ]


@app.get("/{short_code}")
def redirect_to_original(short_code: str, db: Session = Depends(get_db)):
    cached_url = get_cached_url(short_code)
    if cached_url is not None:
        db_url = crud.get_url_by_short_code(db, short_code)  # still needed to update click_count
        if db_url:
            crud.increment_click_count(db, db_url)
        return RedirectResponse(url=cached_url)

    # Cache miss - fall back to the database, then populate the cache.
    db_url = crud.get_url_by_short_code(db, short_code)
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found or has expired")

    crud.increment_click_count(db, db_url)
    cache_url(db_url.short_code, db_url.original_url)
    return RedirectResponse(url=db_url.original_url)
