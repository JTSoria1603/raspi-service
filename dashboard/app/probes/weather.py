from app.cache import cached
from app.config import WEATHER_LOCATION

try:
    import requests
except ImportError:
    requests = None


WEATHER_TTL_SECONDS = 600
WEATHER_FAILURE_TTL_SECONDS = 15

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
    def load():
        if requests is None:
            raise RuntimeError("requests is not installed")

        response = requests.get(
            f"https://wttr.in/{WEATHER_LOCATION}?format=j1",
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()

        current = data["current_condition"][0]
        icon_url = ""
        icon_values = current.get("weatherIconUrl") or []
        if icon_values:
            icon_url = icon_values[0].get("value", "") or ""

        return {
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

    return cached(
        "weather",
        WEATHER_TTL_SECONDS,
        UNKNOWN_WEATHER,
        load,
        failure_ttl_seconds=WEATHER_FAILURE_TTL_SECONDS,
    )
