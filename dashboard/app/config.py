from pathlib import Path


DISPLAY_WIDTH = 128
DISPLAY_HEIGHT = 128
REFRESH_SECONDS = 3

SCREEN_ORDER = ["home", "network", "system", "weather"]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCAL_LOGO_PATH = PROJECT_ROOT / "assets" / "rasp-logo2-transparent.png"
RASPI_LOGO_PATH = Path("/home/tomy/test-touchscreen/images/rasp-logo2-transparent.png")
WEB_DIR = Path(__file__).resolve().parent / "web"
WEB_INDEX_PATH = WEB_DIR / "index.html"
