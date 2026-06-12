import asyncio

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse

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


@app.get("/", response_class=HTMLResponse)
def web_ui():
    return """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TFT Dashboard</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #080a0d;
      --panel: #11161c;
      --panel-2: #171d24;
      --line: #2b3541;
      --text: #e9f0f7;
      --muted: #9aa8b7;
      --cyan: #21d4fd;
      --green: #43d17a;
      --amber: #f5c542;
      --red: #ff5a66;
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      min-height: 100vh;
      background: radial-gradient(circle at 50% 0%, #17202a 0, var(--bg) 42rem);
      color: var(--text);
      font-family: Arial, Helvetica, sans-serif;
      display: grid;
      place-items: center;
      padding: 24px;
      letter-spacing: 0;
    }

    main {
      width: min(100%, 760px);
      display: grid;
      gap: 18px;
    }

    .topbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }

    h1 {
      margin: 0;
      font-size: 22px;
      line-height: 1.2;
      font-weight: 700;
    }

    .status {
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 24px;
      color: var(--muted);
      font-size: 14px;
      white-space: nowrap;
    }

    .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--red);
    }

    .dot.on {
      background: var(--green);
    }

    .stage {
      display: grid;
      grid-template-columns: minmax(260px, 1fr) 220px;
      gap: 18px;
      align-items: start;
    }

    .display-wrap {
      background: #050607;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: clamp(14px, 3vw, 24px);
      box-shadow: 0 22px 60px rgba(0, 0, 0, 0.42);
    }

    .display {
      width: min(100%, 512px);
      aspect-ratio: 1;
      margin: 0 auto;
      display: block;
      background: #000;
      border: 1px solid #1f2933;
      image-rendering: pixelated;
      image-rendering: crisp-edges;
    }

    .controls {
      display: grid;
      gap: 12px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
    }

    .screen-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }

    .nav-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
    }

    button {
      min-height: 42px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--panel-2);
      color: var(--text);
      font: inherit;
      font-size: 14px;
      cursor: pointer;
    }

    button:hover {
      border-color: var(--cyan);
    }

    button.active {
      border-color: var(--cyan);
      color: #071116;
      background: var(--cyan);
      font-weight: 700;
    }

    button.icon {
      font-size: 18px;
      font-weight: 700;
    }

    .metric {
      display: grid;
      gap: 6px;
      border-top: 1px solid var(--line);
      padding-top: 12px;
      color: var(--muted);
      font-size: 13px;
    }

    .metric strong {
      color: var(--text);
      font-size: 14px;
      font-weight: 600;
    }

    @media (max-width: 680px) {
      body {
        padding: 16px;
        align-items: start;
      }

      .topbar {
        align-items: flex-start;
        flex-direction: column;
      }

      .stage {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <main>
    <div class="topbar">
      <h1>TFT Dashboard</h1>
      <div class="status"><span id="dot" class="dot"></span><span id="status">loading</span></div>
    </div>

    <section class="stage">
      <div class="display-wrap">
        <img id="preview" class="display" src="/preview-large.png" alt="TFT dashboard preview">
      </div>

      <aside class="controls">
        <div id="screens" class="screen-grid"></div>

        <div class="nav-grid">
          <button class="icon" type="button" title="Anterior" onclick="nav('prev')">&lt;</button>
          <button class="icon" type="button" title="Refrescar" onclick="refresh()">R</button>
          <button class="icon" type="button" title="Siguiente" onclick="nav('next')">&gt;</button>
        </div>

        <div class="metric">
          <strong id="screen">-</strong>
          <span id="system">-</span>
        </div>
      </aside>
    </section>
  </main>

  <script>
    const preview = document.getElementById("preview");
    const screens = document.getElementById("screens");
    const statusText = document.getElementById("status");
    const dot = document.getElementById("dot");
    const screenText = document.getElementById("screen");
    const systemText = document.getElementById("system");

    function bustPreviewCache() {
      preview.src = "/preview-large.png?t=" + Date.now();
    }

    async function api(path, options) {
      const response = await fetch(path, options);
      if (!response.ok) {
        throw new Error(await response.text());
      }
      return response.json();
    }

    async function loadState() {
      const state = await api("/state");
      renderScreens(state);
      dot.classList.toggle("on", state.display_enabled);
      statusText.textContent = state.display_enabled ? "display on" : "mirror";
      screenText.textContent = state.screen;

      const sys = await api("/system");
      systemText.textContent = "CPU " + sys.cpu_temp + " / RAM " + Math.round(sys.ram_percent) + "%";
      return state;
    }

    function renderScreens(state) {
      screens.innerHTML = "";
      state.available_screens.forEach((name) => {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = name;
        button.className = name === state.screen ? "active" : "";
        button.onclick = () => setScreen(name);
        screens.appendChild(button);
      });
    }

    async function setScreen(name) {
      await api("/screen/" + name, { method: "POST" });
      await loadState();
      bustPreviewCache();
    }

    async function nav(direction) {
      await api("/nav/" + direction, { method: "POST" });
      await loadState();
      bustPreviewCache();
    }

    async function refresh() {
      await api("/refresh", { method: "POST" });
      await loadState();
      bustPreviewCache();
    }

    async function tick() {
      try {
        await loadState();
        bustPreviewCache();
      } catch (error) {
        statusText.textContent = "offline";
        dot.classList.remove("on");
      }
    }

    tick();
    setInterval(tick, 1000);
  </script>
</body>
</html>
    """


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


@app.get("/preview-large.png")
def preview_large_png():
    return StreamingResponse(controller.preview_png(scale=4), media_type="image/png")
