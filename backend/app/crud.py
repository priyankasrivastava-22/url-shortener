from sqlalchemy.orm import Session

from app import models
from app.utils import encode_base62


def create_url(db: Session, original_url: str) -> models.URL:
    # Insert first (without short_code) to get the auto-increment id,
    # then derive the short_code from that id and update the row.
    db_url = models.URL(original_url=original_url)
    db.add(db_url)
    db.commit()
    db.refresh(db_url)

    db_url.short_code = encode_base62(db_url.id)
    db.commit()
    db.refresh(db_url)

    return db_url


def get_url_by_short_code(db: Session, short_code: str) -> models.URL | None:
    return db.query(models.URL).filter(models.URL.short_code == short_code).first()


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
