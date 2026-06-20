import time
import logging


_ttl_cache = {}
logger = logging.getLogger(__name__)


def cached(key, ttl_seconds, fallback, loader, failure_ttl_seconds=None):
    now = time.monotonic()
    entry = _ttl_cache.get(key)
    if entry is None:
        cached_at, value, entry_ttl = 0, None, ttl_seconds
    elif len(entry) == 2:
        cached_at, value = entry
        entry_ttl = ttl_seconds
    else:
        cached_at, value, entry_ttl = entry

    if value is not None and now - cached_at < entry_ttl:
        return value

    try:
        value = loader()
    except Exception as exc:
        logger.warning("Probe %s failed: %s", key, exc)
        if value is not None:
            _ttl_cache[key] = now, value, ttl_seconds
            return value
        value = fallback
        cache_ttl = failure_ttl_seconds if failure_ttl_seconds is not None else ttl_seconds
    else:
        cache_ttl = ttl_seconds

    if cache_ttl > 0:
        _ttl_cache[key] = now, value, cache_ttl
    return value
