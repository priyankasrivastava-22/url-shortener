import json
import os

import redis

REDIS_URL = os.getenv("REDIS_URL")  

redis_client: redis.Redis | None = None
if REDIS_URL:
    try:
        redis_client = redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=2)
        redis_client.ping()
    except Exception:
        redis_client = None


def cache_url(short_code: str, original_url: str, ttl_seconds: int = 3600) -> None:
    """Cache-aside write: store the short_code -> original_url mapping so the
    next redirect can skip the database read entirely."""
    if redis_client is None:
        return
    try:
        redis_client.set(
            f"url:{short_code}",
            json.dumps({"original_url": original_url}),
            ex=ttl_seconds,
        )
    except Exception:
        pass  


def get_cached_url(short_code: str) -> str | None:
    if redis_client is None:
        return None
    try:
        raw = redis_client.get(f"url:{short_code}")
        if raw is None:
            return None
        return json.loads(raw)["original_url"]
    except Exception:
        return None


def invalidate_cache(short_code: str) -> None:
    if redis_client is None:
        return
    try:
        redis_client.delete(f"url:{short_code}")
    except Exception:
        pass
