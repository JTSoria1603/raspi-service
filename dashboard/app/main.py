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
      background: #000;
      border: 1px solid #1f2933;
      position: relative;
      overflow: hidden;
      font-family: "Segoe UI", Arial, Helvetica, sans-serif;
      container-type: inline-size;
    }

    .display-inner {
      position: absolute;
      inset: 0;
      padding: 5.5%;
      color: #fff;
    }

    .screen-head {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px;
      align-items: start;
      min-height: 24%;
      border-bottom: 4px solid #001cff;
    }

    .welcome {
      display: grid;
      gap: 0.5cqw;
      line-height: 1;
    }

    .welcome strong,
    .clock {
      font-size: clamp(24px, 8.5cqw, 43px);
      font-weight: 800;
      text-shadow: 0 0 10px rgba(255, 255, 255, 0.35);
    }

    .welcome span {
      color: #00e7ef;
      font-size: clamp(22px, 8cqw, 40px);
      font-weight: 700;
      text-shadow: 0 0 10px rgba(0, 231, 239, 0.32);
    }

    .home-body {
      position: absolute;
      inset: 29% 5.5% 18% 5.5%;
      display: grid;
      grid-template-columns: 1.25fr 0.75fr;
      gap: 4%;
      align-items: center;
    }

    .readouts {
      display: grid;
      gap: 5.5%;
      height: 100%;
      align-content: center;
      line-height: 1;
    }

    .readout {
      display: flex;
      align-items: baseline;
      gap: 0.55ch;
      min-width: 0;
      font-size: clamp(22px, 8cqw, 40px);
      font-weight: 800;
      white-space: nowrap;
    }

    .readout .label {
      color: var(--readout-color);
      text-shadow: 0 0 10px color-mix(in srgb, var(--readout-color), transparent 60%);
    }

    .readout .value {
      color: #f5f7fb;
      text-shadow: 0 0 10px rgba(255, 255, 255, 0.28);
    }

    .readout.compact {
      font-size: clamp(20px, 7.2cqw, 36px);
    }

    .art-stack {
      display: grid;
      gap: 11%;
      justify-items: center;
      align-content: center;
      height: 100%;
    }

    .berry {
      width: 34%;
      min-width: 86px;
      aspect-ratio: 1;
      position: relative;
    }

    .berry .fruit,
    .berry .seed,
    .berry .leaf {
      position: absolute;
      border-radius: 50%;
    }

    .berry .fruit {
      inset: 28% 18% 10% 18%;
      background: #e91b5f;
      filter: drop-shadow(0 0 8px rgba(233, 27, 95, 0.55));
      clip-path: polygon(50% 0, 82% 16%, 100% 50%, 78% 88%, 50% 100%, 22% 88%, 0 50%, 18% 16%);
    }

    .berry .seed {
      width: 23%;
      height: 23%;
      background: #7a1238;
      border: 2px solid #070707;
    }

    .berry .s1 { left: 39%; top: 31%; }
    .berry .s2 { left: 20%; top: 48%; }
    .berry .s3 { left: 55%; top: 48%; }
    .berry .s4 { left: 36%; top: 65%; }
    .berry .s5 { left: 65%; top: 69%; }
    .berry .s6 { left: 14%; top: 72%; }

    .berry .leaf {
      width: 32%;
      height: 18%;
      background: #63cc39;
      top: 9%;
      filter: drop-shadow(0 0 6px rgba(99, 204, 57, 0.5));
    }

    .berry .l1 {
      left: 26%;
      transform: rotate(28deg);
      border-radius: 80% 20% 80% 20%;
    }

    .berry .l2 {
      right: 24%;
      transform: rotate(-28deg);
      border-radius: 20% 80% 20% 80%;
    }

    .cloud {
      width: 42%;
      min-width: 108px;
      height: 22%;
      min-height: 46px;
      position: relative;
      filter: drop-shadow(0 0 8px rgba(255, 255, 255, 0.3));
    }

    .cloud::before,
    .cloud::after,
    .cloud span {
      content: "";
      position: absolute;
      background: #fff;
      border-radius: 999px;
    }

    .cloud::before {
      left: 4%;
      right: 5%;
      bottom: 8%;
      height: 42%;
    }

    .cloud::after {
      left: 28%;
      top: 6%;
      width: 40%;
      height: 68%;
    }

    .cloud span:first-child {
      left: 10%;
      top: 28%;
      width: 38%;
      height: 52%;
    }

    .cloud span:last-child {
      right: 10%;
      top: 34%;
      width: 32%;
      height: 46%;
    }

    .screen-foot {
      position: absolute;
      left: 5.5%;
      right: 5.5%;
      bottom: 5.5%;
      height: 13%;
      border-top: 4px solid #001cff;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px;
      align-items: end;
    }

    .tail-ip {
      font-size: clamp(20px, 7.2cqw, 36px);
      font-weight: 800;
      line-height: 1;
      text-shadow: 0 0 10px rgba(255, 255, 255, 0.26);
    }

    .tail-dot {
      width: clamp(22px, 7.2cqw, 38px);
      aspect-ratio: 1;
      border-radius: 50%;
      background: #07940f;
      box-shadow: 0 0 10px rgba(7, 148, 15, 0.55);
    }

    .mirror-panel {
      position: absolute;
      inset: 5.5%;
      display: grid;
      gap: 4%;
      align-content: start;
      color: #fff;
    }

    .mirror-title {
      padding-bottom: 4%;
      border-bottom: 4px solid #001cff;
      font-size: clamp(24px, 8cqw, 42px);
      font-weight: 800;
    }

    .mirror-row {
      display: grid;
      gap: 1%;
      font-size: clamp(20px, 6.8cqw, 34px);
      font-weight: 750;
      line-height: 1.08;
    }

    .mirror-row span {
      color: #00e7ef;
      font-size: 0.72em;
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
        <div id="preview" class="display" role="img" aria-label="TFT dashboard preview"></div>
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
    const screens = document.getElementById("screens");
    const statusText = document.getElementById("status");
    const dot = document.getElementById("dot");
    const screenText = document.getElementById("screen");
    const systemText = document.getElementById("system");

    function escapeText(value) {
      return String(value ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      }[char]));
    }

    function nowText() {
      return new Intl.DateTimeFormat("es-AR", {
        hour: "2-digit",
        minute: "2-digit",
        hour12: false
      }).format(new Date());
    }

    function renderHome(sys) {
      const tail = sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP";
      const tailOnline = sys.tailscale_online ? "green" : "red";
      return `
        <div class="display-inner">
          <div class="screen-head">
            <div class="welcome">
              <strong>Bienvenido</strong>
              <span>Tomy</span>
            </div>
            <div class="clock">${nowText()}</div>
          </div>

          <div class="home-body">
            <div class="readouts">
              <div class="readout" style="--readout-color:#00a919">
                <span class="label">IP:</span>
                <span class="value">${escapeText(sys.local_ip)}</span>
              </div>
              <div class="readout compact" style="--readout-color:#dfe600">
                <span class="label">CPU:${escapeText(sys.cpu_temp)}</span>
              </div>
              <div class="readout compact" style="--readout-color:#dfe600">
                <span class="label">RAM:${Math.round(sys.ram_percent)}%</span>
              </div>
              <div class="readout compact" style="--readout-color:#00e7ef">
                <span class="label">Clima:${escapeText(sys.weather_temp)}C</span>
              </div>
            </div>

            <div class="art-stack">
              <div class="berry" aria-hidden="true">
                <div class="leaf l1"></div><div class="leaf l2"></div>
                <div class="fruit"></div>
                <div class="seed s1"></div><div class="seed s2"></div><div class="seed s3"></div>
                <div class="seed s4"></div><div class="seed s5"></div><div class="seed s6"></div>
              </div>
              <div class="cloud" aria-hidden="true"><span></span><span></span></div>
            </div>
          </div>

          <div class="screen-foot">
            <div class="tail-ip">TS:${escapeText(tail)}</div>
            <div class="tail-dot" style="background:${tailOnline}"></div>
          </div>
        </div>
      `;
    }

    function renderDetailScreen(state, sys) {
      const rowsByScreen = {
        network: [
          ["Local IP", sys.local_ip],
          ["Tailscale", sys.tailscale_ip],
          ["Status", sys.tailscale_online ? "online" : "offline"]
        ],
        system: [
          ["CPU temp", sys.cpu_temp],
          ["RAM", Math.round(sys.ram_percent) + "%"]
        ],
        weather: [
          ["Concepcion", sys.weather_temp + "C"],
          ["Estado", sys.weather_desc]
        ]
      };
      const rows = rowsByScreen[state.screen] || [];
      return `
        <div class="mirror-panel">
          <div class="mirror-title">${escapeText(state.screen)}</div>
          ${rows.map(([label, value]) => `
            <div class="mirror-row">
              <span>${escapeText(label)}</span>
              <strong>${escapeText(value)}</strong>
            </div>
          `).join("")}
        </div>
      `;
    }

    function renderMirror(state, sys) {
      const preview = document.getElementById("preview");
      preview.innerHTML = state.screen === "home"
        ? renderHome(sys)
        : renderDetailScreen(state, sys);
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
      renderMirror(state, sys);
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
    }

    async function nav(direction) {
      await api("/nav/" + direction, { method: "POST" });
      await loadState();
    }

    async function refresh() {
      await api("/refresh", { method: "POST" });
      await loadState();
    }

    async function tick() {
      try {
        await loadState();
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
