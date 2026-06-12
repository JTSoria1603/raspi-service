import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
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

from app.models import (
    DashboardStateResponse,
    DebugSnapshotResponse,
    HealthResponse,
    PublicConfigResponse,
    SystemSnapshotResponse,
)
from app.security import require_api_token
from app.state import DashboardController
from app.weather_icons import weather_icon_bytes


controller = DashboardController()


async def refresh_loop():
    while True:
        await asyncio.to_thread(controller.refresh)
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


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    return response


@app.get("/health", response_model=HealthResponse)
def health():
    return {"ok": True}


@app.get("/debug/display", response_model=DashboardStateResponse, dependencies=[Depends(require_api_token)])
def debug_display():
    return controller.state()


@app.get("/debug/snapshot", response_model=DebugSnapshotResponse, dependencies=[Depends(require_api_token)])
def debug_snapshot():
    return controller.debug()


@app.get("/")
def web_ui():
    return FileResponse(WEB_INDEX_PATH)


@app.get("/state", response_model=DashboardStateResponse)
def state():
    return controller.state()


@app.get("/config", response_model=PublicConfigResponse)
def public_config():
    return {
        "weather_display_name": WEATHER_DISPLAY_NAME,
        "refresh_seconds": REFRESH_SECONDS,
    }


@app.get("/logo.png")
def logo_png():
    for path in (LOCAL_LOGO_PATH, RASPI_LOGO_PATH):
        if path.exists():
            return FileResponse(path)

    raise HTTPException(status_code=404, detail="Logo not found")


@app.get("/weather/icon.png")
async def weather_icon_png(size: int = 128):
    size = max(16, min(size, 256))
    system_snapshot = await asyncio.to_thread(controller.system)
    icon = await asyncio.to_thread(
        weather_icon_bytes,
        system_snapshot.get("weather_icon_url"),
        size=(size, size),
    )
    if not icon:
        raise HTTPException(status_code=404, detail="Weather icon not found")

    return StreamingResponse(icon, media_type="image/png")


@app.get("/system", response_model=SystemSnapshotResponse)
def system():
    return controller.system()


@app.post(
    "/screen/{screen_name}",
    response_model=DashboardStateResponse,
    dependencies=[Depends(require_api_token)],
)
async def set_screen(screen_name: str):
    result = await asyncio.to_thread(controller.set_screen, screen_name)
    if result is None:
        raise HTTPException(status_code=404, detail="Unknown screen")
    return result


@app.post("/nav/next", response_model=DashboardStateResponse, dependencies=[Depends(require_api_token)])
async def nav_next():
    return await asyncio.to_thread(controller.next_screen)


@app.post("/nav/prev", response_model=DashboardStateResponse, dependencies=[Depends(require_api_token)])
async def nav_previous():
    return await asyncio.to_thread(controller.previous_screen)


@app.post("/refresh", response_model=DashboardStateResponse, dependencies=[Depends(require_api_token)])
async def refresh():
    return await asyncio.to_thread(controller.refresh)


@app.post("/theme/{theme}", response_model=DashboardStateResponse, dependencies=[Depends(require_api_token)])
async def set_theme(theme: str):
    if theme not in {"dark", "light"}:
        raise HTTPException(status_code=400, detail="Theme must be dark or light")
    return await asyncio.to_thread(controller.set_theme, theme)


@app.get("/preview.png")
async def preview_png():
    preview = await asyncio.to_thread(controller.preview_png)
    return StreamingResponse(preview, media_type="image/png")


@app.get("/preview-large.png")
async def preview_large_png():
    preview = await asyncio.to_thread(controller.preview_png, scale=4)
    return StreamingResponse(preview, media_type="image/png")

