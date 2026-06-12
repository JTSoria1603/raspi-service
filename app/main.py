import asyncio

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse

from app.config import REFRESH_SECONDS
from app.state import DashboardController


app = FastAPI(title="TFT Dashboard API")
controller = DashboardController()
refresh_task = None


async def refresh_loop():
    while True:
        controller.refresh()
        await asyncio.sleep(REFRESH_SECONDS)


@app.on_event("startup")
async def startup():
    global refresh_task
    refresh_task = asyncio.create_task(refresh_loop())


@app.on_event("shutdown")
async def shutdown():
    if refresh_task:
        refresh_task.cancel()


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/state")
def state():
    return controller.state()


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
