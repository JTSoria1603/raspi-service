import os
from pathlib import Path


def get_int_env(name, default):
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def get_float_env(name, default):
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def get_path_env(name, default):
    value = os.getenv(name)
    if not value:
        return Path(default)
    return Path(value)


DISPLAY_WIDTH = get_int_env("DASHBOARD_DISPLAY_WIDTH", 128)
DISPLAY_HEIGHT = get_int_env("DASHBOARD_DISPLAY_HEIGHT", 128)
REFRESH_SECONDS = get_float_env("DASHBOARD_REFRESH_SECONDS", 3)
DASHBOARD_HOST = os.getenv("DASHBOARD_HOST", "0.0.0.0")
DASHBOARD_PORT = get_int_env("DASHBOARD_PORT", 8000)
DASHBOARD_API_TOKEN = os.getenv("DASHBOARD_API_TOKEN", "")

SCREEN_ORDER = ["home", "network", "system", "weather"]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCAL_LOGO_PATH = PROJECT_ROOT / "assets" / "rasp-logo2-transparent.png"
RASPI_LOGO_PATH = get_path_env(
    "DASHBOARD_LOGO_PATH",
    "/home/tomy/test-touchscreen/images/rasp-logo2-transparent.png",
)
WEB_DIR = Path(__file__).resolve().parent / "web"
WEB_INDEX_PATH = WEB_DIR / "index.html"
DASHBOARD_STATE_PATH = get_path_env("DASHBOARD_STATE_PATH", PROJECT_ROOT / "dashboard_state.json")

WEATHER_LOCATION = os.getenv("DASHBOARD_WEATHER_LOCATION", "Concepcion,Tucuman,Argentina")
WEATHER_DISPLAY_NAME = os.getenv("DASHBOARD_WEATHER_DISPLAY_NAME", "Concepcion")
INTERNET_CHECK_HOST = os.getenv("DASHBOARD_INTERNET_HOST", "1.1.1.1")
INTERNET_CHECK_PORT = get_int_env("DASHBOARD_INTERNET_PORT", 53)
