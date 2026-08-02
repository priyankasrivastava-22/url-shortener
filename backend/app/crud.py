from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app import models
from app.utils import generate_hash_code

MAX_COLLISION_RETRIES = 5


def create_url(db: Session, original_url: str, expires_in_days: int | None = None) -> models.URL:
    """
    Create a shortened URL using hash-based code generation.

    Collision handling: hash the URL; if that code is already taken by a
    DIFFERENT url, retry with a salted hash (url + attempt number) until a
    free code is found or we give up after MAX_COLLISION_RETRIES.
    """
    for attempt in range(MAX_COLLISION_RETRIES):
        salt = "" if attempt == 0 else str(attempt)
        candidate = generate_hash_code(original_url, salt=salt)

        existing = get_url_by_short_code(db, candidate, ignore_expiry=True)
        if existing is None:
            short_code = candidate
            break
        if existing.original_url == original_url:
            return existing

    else:
        raise RuntimeError("Could not generate a unique short code, try again")

    expires_at = None
    if expires_in_days is not None:
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)

    db_url = models.URL(
        original_url=original_url,
        short_code=short_code,
        expires_at=expires_at,
    )
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    return db_url


def get_url_by_short_code(db: Session, short_code: str, ignore_expiry: bool = False) -> models.URL | None:
    db_url = db.query(models.URL).filter(models.URL.short_code == short_code).first()

    if db_url is None or ignore_expiry:
        return db_url

    if db_url.expires_at is not None:
        expires_at = db_url.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < datetime.now(timezone.utc):
            return None  # treat expired links as not found

    return db_url


def increment_click_count(db: Session, db_url: models.URL) -> models.URL:
    db_url.click_count += 1
    db.commit()
    db.refresh(db_url)
    return db_url


def get_all_urls(db: Session, limit: int = 50) -> list[models.URL]:
    return (
        db.query(models.URL)
        .order_by(models.URL.created_at.desc())
        .limit(limit)
        .all()
    )
