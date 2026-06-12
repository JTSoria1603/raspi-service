import json
import logging

from app.config import DASHBOARD_STATE_PATH


logger = logging.getLogger(__name__)
VALID_THEMES = {"dark", "light"}
DEFAULT_PREFERENCES = {
    "theme": "dark",
}


def normalize_theme(theme):
    return theme if theme in VALID_THEMES else DEFAULT_PREFERENCES["theme"]


def load_preferences():
    try:
        with DASHBOARD_STATE_PATH.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return dict(DEFAULT_PREFERENCES)
    except Exception as exc:
        logger.warning("Could not load dashboard preferences: %s", exc)
        return dict(DEFAULT_PREFERENCES)

    return {
        "theme": normalize_theme(data.get("theme")),
    }


def save_preferences(preferences):
    DASHBOARD_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DASHBOARD_STATE_PATH.open("w", encoding="utf-8") as file:
        json.dump(preferences, file, indent=2)
