import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse

from app.config import (
    DASHBOARD_HOST,
    DASHBOARD_PORT,
    LOCAL_LOGO_PATH,
    RASPI_LOGO_PATH,
    REFRESH_SECONDS,
    WEATHER_LOCATION,
    WEATHER_DISPLAY_NAME,
    WEB_DIR,
    WEB_INDEX_PATH,
)
from app.logging_config import configure_logging
configure_logging()
logger = logging.getLogger(__name__)

from app.rendering import weather_icon_bytes
from app.state import DashboardController


controller = DashboardController()


async def refresh_loop():
    while True:
        controller.refresh()
        await asyncio.sleep(REFRESH_SECONDS)


@asynccontextmanager
async def lifespan(app):
    logger.info(
        "Dashboard starting host=%s port=%s refresh=%ss weather=%s",
        DASHBOARD_HOST,
        DASHBOARD_PORT,
        REFRESH_SECONDS,
        WEATHER_LOCATION,
    )
    logger.info(
        "Display status enabled=%s error=%s",
        controller.display.enabled,
        controller.display.error,
    )
    refresh_task = asyncio.create_task(refresh_loop())
    try:
        yield
    finally:
        logger.info("Dashboard stopping")
        refresh_task.cancel()
        try:
            await refresh_task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="TFT Dashboard API", lifespan=lifespan)
app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/debug/display")
def debug_display():
    state = controller.state()
    return {
        "screen": state["screen"],
        "available_screens": state["available_screens"],
        "display_enabled": state["display_enabled"],
        "display_error": state["display_error"],
        "last_render_at": state["last_render_at"],
        "render_count": state["render_count"],
    }


@app.get("/debug/snapshot")
def debug_snapshot():
    return controller.debug()


@app.get("/")
def web_ui():
    return FileResponse(WEB_INDEX_PATH)


@app.get("/state")
def state():
    return controller.state()


@app.get("/config")
def public_config():
    return {"weather_display_name": WEATHER_DISPLAY_NAME}


@app.get("/logo.png")
def logo_png():
    for path in (LOCAL_LOGO_PATH, RASPI_LOGO_PATH):
        if path.exists():
            return FileResponse(path)

    raise HTTPException(status_code=404, detail="Logo not found")


@app.get("/weather/icon.png")
def weather_icon_png(size: int = 128):
    size = max(16, min(size, 256))
    system_snapshot = controller.system()
    icon = weather_icon_bytes(system_snapshot.get("weather_icon_url"), size=(size, size))
    if not icon:
        raise HTTPException(status_code=404, detail="Weather icon not found")

    return StreamingResponse(icon, media_type="image/png")


@app.get("/system")
def system():
    return controller.system()


@app.post("/screen/{screen_name}")
def set_screen(screen_name: str):
    result = controller.set_screen(screen_name)
    if result is None:
        raise HTTPException(status_code=404, detail="Unknown screen")
    return result


@app.post("/nav/next")
def nav_next():
    return controller.next_screen()


@app.post("/nav/prev")
def nav_previous():
    return controller.previous_screen()


@app.post("/refresh")
def refresh():
    return controller.refresh()


@app.get("/preview.png")
def preview_png():
    return StreamingResponse(controller.preview_png(), media_type="image/png")


@app.get("/preview-large.png")
def preview_large_png():
    return StreamingResponse(controller.preview_png(scale=4), media_type="image/png")

