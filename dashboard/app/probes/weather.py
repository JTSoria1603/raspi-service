import logging
import time

from app.config import WEATHER_LOCATION

try:
    import requests
except ImportError:
    requests = None


WEATHER_TTL_SECONDS = 600
_weather_cache = None
_weather_cache_at = 0
logger = logging.getLogger(__name__)

UNKNOWN_WEATHER = {
    "temp": "--",
    "feels_like": "--",
    "desc": "unknown",
    "code": "",
    "icon_url": "",
    "humidity": "--",
    "wind_kmph": "--",
    "precip_mm": "--",
    "pressure_mb": "--",
    "observed_at": "--",
}


def get_weather():
    global _weather_cache, _weather_cache_at

    now = time.monotonic()
    if _weather_cache and now - _weather_cache_at < WEATHER_TTL_SECONDS:
        return _weather_cache

    if requests is None:
        return UNKNOWN_WEATHER

    try:
        data = requests.get(
            f"https://wttr.in/{WEATHER_LOCATION}?format=j1",
            timeout=5,
        ).json()

        current = data["current_condition"][0]
        icon_url = ""
        icon_values = current.get("weatherIconUrl") or []
        if icon_values:
            icon_url = icon_values[0].get("value", "") or ""

        _weather_cache = {
            "temp": current.get("temp_C", "--"),
            "feels_like": current.get("FeelsLikeC", "--"),
            "desc": current.get("weatherDesc", [{"value": "unknown"}])[0].get("value", "unknown"),
            "code": current.get("weatherCode", ""),
            "icon_url": icon_url,
            "humidity": current.get("humidity", "--"),
            "wind_kmph": current.get("windspeedKmph", "--"),
            "precip_mm": current.get("precipMM", "--"),
            "pressure_mb": current.get("pressure", "--"),
            "observed_at": current.get("localObsDateTime", "--"),
        }
        _weather_cache_at = now
        return _weather_cache
    except Exception as exc:
        logger.warning("Weather probe failed: %s", exc)
        if _weather_cache:
            return _weather_cache
        return UNKNOWN_WEATHER
