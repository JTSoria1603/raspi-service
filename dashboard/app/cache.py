import time
import logging


_ttl_cache = {}
logger = logging.getLogger(__name__)


def cached(key, ttl_seconds, fallback, loader):
    now = time.monotonic()
    cached_at, value = _ttl_cache.get(key, (0, None))
    if value is not None and now - cached_at < ttl_seconds:
        return value

    try:
        value = loader()
    except Exception as exc:
        logger.warning("Probe %s failed: %s", key, exc)
        if value is not None:
            return value
        value = fallback

    _ttl_cache[key] = now, value
    return value
