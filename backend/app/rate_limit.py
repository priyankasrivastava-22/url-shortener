from app.cache import redis_client


def is_rate_limited(client_ip: str, limit: int = 10, window_seconds: int = 60) -> bool:
    """
    Fixed-window rate limiter: allows `limit` requests per `window_seconds`
    per client IP, using Redis's atomic INCR.

    First request in a window creates the counter key with an expiry equal to
    the window length. Every subsequent request in that same window just
    increments the counter - once it exceeds `limit`, the request is blocked
    until the key expires and the window resets.

    Fails OPEN: if Redis is unavailable, we don't block requests (a portfolio
    project shouldn't go down because a cache is unreachable) - but a
    production system handling abuse-prone traffic might choose to fail
    CLOSED instead (block by default when the limiter itself is down).
    """
    if redis_client is None:
        return False  

    key = f"ratelimit:shorten:{client_ip}"
    try:
        current = redis_client.incr(key)
        if current == 1:
            redis_client.expire(key, window_seconds)
        return current > limit
    except Exception:
        return False
