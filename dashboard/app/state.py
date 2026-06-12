import logging
import threading
import time
from datetime import datetime
from io import BytesIO

from PIL import Image

from app.config import SCREEN_ORDER
from app.display import DisplayDriver
from app.preferences import load_preferences, normalize_theme, save_preferences
from app.screens import home, network, system, weather
from app.snapshot import get_system_snapshot


logger = logging.getLogger(__name__)
SLOW_REFRESH_SECONDS = 1.0

SCREEN_RENDERERS = {
    "home": home.render,
    "network": network.render,
    "system": system.render,
    "weather": weather.render,
}


class DashboardController:
    def __init__(self):
        self._lock = threading.Lock()
        self._refresh_lock = threading.Lock()
        self.display = DisplayDriver()
        self.preferences = load_preferences()
        self.current_screen = SCREEN_ORDER[0]
        self.last_snapshot = None
        self.last_image = None
        self.last_render_at = None
        self.render_count = 0
        self.refresh()

    @property
    def available_screens(self):
        return list(SCREEN_ORDER)

    def state(self):
        with self._lock:
            return {
                "screen": self.current_screen,
                "available_screens": self.available_screens,
                "display_enabled": self.display.enabled,
                "display_error": self.display.error,
                "last_render_at": self.last_render_at,
                "render_count": self.render_count,
                "theme": self.preferences["theme"],
            }

    def system(self):
        with self._lock:
            if self.last_snapshot is None:
                self.last_snapshot = get_system_snapshot()
            return self.last_snapshot.to_dict()

    def set_screen(self, screen_name):
        if screen_name not in SCREEN_RENDERERS:
            return None

        with self._lock:
            self.current_screen = screen_name

        return self.refresh()

    def next_screen(self):
        with self._lock:
            index = SCREEN_ORDER.index(self.current_screen)
            self.current_screen = SCREEN_ORDER[(index + 1) % len(SCREEN_ORDER)]

        return self.refresh()

    def previous_screen(self):
        with self._lock:
            index = SCREEN_ORDER.index(self.current_screen)
            self.current_screen = SCREEN_ORDER[(index - 1) % len(SCREEN_ORDER)]

        return self.refresh()

    def set_theme(self, theme):
        theme = normalize_theme(theme)
        with self._lock:
            self.preferences["theme"] = theme
            save_preferences(self.preferences)

        return self.refresh()

    def refresh(self):
        with self._refresh_lock:
            started_at = time.monotonic()
            snapshot = get_system_snapshot()

            with self._lock:
                screen = self.current_screen
                theme = self.preferences["theme"]
                renderer = SCREEN_RENDERERS[screen]
                image = renderer(snapshot, theme)
                self.last_snapshot = snapshot
                self.last_image = image
                self.last_render_at = datetime.now().isoformat(timespec="seconds")
                self.render_count += 1

            self.display.show(image)
            elapsed = time.monotonic() - started_at
            if elapsed > SLOW_REFRESH_SECONDS:
                logger.warning("Slow refresh screen=%s duration=%.2fs", screen, elapsed)
        return self.state()

    def debug(self):
        with self._lock:
            snapshot = self.last_snapshot.to_dict() if self.last_snapshot else None
            return {
                "screen": self.current_screen,
                "available_screens": self.available_screens,
                "display_enabled": self.display.enabled,
                "display_error": self.display.error,
                "last_render_at": self.last_render_at,
                "render_count": self.render_count,
                "theme": self.preferences["theme"],
                "snapshot": snapshot,
            }

    def preview_png(self, scale=1):
        with self._lock:
            image = self.last_image

        if image is None:
            self.refresh()
            with self._lock:
                image = self.last_image

        if scale > 1:
            width, height = image.size
            image = image.resize((width * scale, height * scale), Image.Resampling.LANCZOS)

        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
