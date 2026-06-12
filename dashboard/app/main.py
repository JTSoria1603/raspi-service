import asyncio

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse

from app.config import LOCAL_LOGO_PATH, RASPI_LOGO_PATH, REFRESH_SECONDS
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
      --green: #00ff47;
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
      font-family: "Trebuchet MS", "Segoe UI", Arial, Helvetica, sans-serif;
      display: grid;
      place-items: center;
      padding: clamp(14px, 3vw, 32px);
      letter-spacing: 0;
    }

    main {
      width: min(100%, 980px);
      display: grid;
      gap: clamp(12px, 2vw, 18px);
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
      grid-template-columns: minmax(320px, 1fr) minmax(210px, 240px);
      gap: clamp(12px, 2vw, 18px);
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
      width: min(100%, 640px, calc(100vh - 190px));
      min-width: 0;
      aspect-ratio: 1;
      margin: 0 auto;
      background: #000;
      border: 1px solid #1f2933;
      position: relative;
      overflow: hidden;
      font-family: "Trebuchet MS", "Segoe UI", Arial, Helvetica, sans-serif;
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
      font-weight: 900;
      letter-spacing: 0;
      text-shadow: 0 0 8px rgba(255, 255, 255, 0.32);
    }

    .welcome span {
      color: #00e7ef;
      font-size: clamp(22px, 8cqw, 40px);
      font-weight: 900;
      letter-spacing: 0;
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
      font-weight: 900;
      white-space: nowrap;
      letter-spacing: 0;
    }

    .readout .label {
      color: var(--readout-color);
      text-shadow: 0 0 9px color-mix(in srgb, var(--readout-color), transparent 50%);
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
      min-width: 92px;
      aspect-ratio: 1;
      object-fit: contain;
      filter: drop-shadow(0 0 10px rgba(255, 45, 105, 0.5));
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
      font-weight: 900;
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
      gap: 2.8%;
      align-content: start;
      color: #fff;
    }

    .mirror-title {
      padding-bottom: 3%;
      border-bottom: 4px solid #001cff;
      font-size: clamp(24px, 8cqw, 42px);
      font-weight: 800;
    }

    .mirror-row {
      display: grid;
      gap: 0.5%;
      font-size: clamp(17px, 5.2cqw, 27px);
      font-weight: 750;
      line-height: 1.08;
    }

    .mirror-row span {
      color: #00e7ef;
      font-size: 0.72em;
    }

    .compact-display {
      position: absolute;
      inset: 0;
      padding: 3.2%;
      color: #fff;
      font-family: "Trebuchet MS", "Segoe UI", Arial, Helvetica, sans-serif;
    }

    .compact-head {
      height: 16.4%;
      border-bottom: 4px solid #001cff;
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: start;
      margin: 0 -3.2%;
      padding: 0.5% 3.2% 0;
      font-size: clamp(14px, 4.2cqw, 22px);
      font-weight: 800;
    }

    .system-body {
      position: absolute;
      left: 3.2%;
      right: 3.2%;
      top: 21%;
      bottom: 17%;
      display: grid;
      gap: 3.5%;
      align-content: start;
    }

    .system-line {
      display: grid;
      gap: 2px;
    }

    .system-labels {
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: baseline;
      font-size: clamp(13px, 4.7cqw, 24px);
      font-weight: 900;
      line-height: 1;
    }

    .system-labels .name {
      color: var(--metric-color);
      text-shadow: 0 0 8px color-mix(in srgb, var(--metric-color), transparent 45%);
    }

    .system-labels .value {
      color: #fff;
      text-shadow: 0 0 8px rgba(255, 255, 255, 0.24);
    }

    .system-bar {
      height: clamp(7px, 2cqw, 11px);
      border: 2px solid #fff;
      background: #050505;
    }

    .system-fill {
      height: 100%;
      width: min(max(var(--percent), 0%), 100%);
      background: var(--metric-color);
    }

    .system-bottom {
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 3%;
      color: #fff;
      font-size: clamp(12px, 4cqw, 20px);
      font-weight: 800;
      line-height: 1;
    }

    .system-extra {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 2%;
      margin-top: 2%;
    }

    .system-chip {
      border: 1px solid #24313f;
      background: #05090d;
      padding: 7% 8%;
      min-width: 0;
    }

    .system-chip span {
      display: block;
      color: #00e7ef;
      font-size: clamp(8px, 2.7cqw, 14px);
      font-weight: 800;
      line-height: 1;
      margin-bottom: 4px;
    }

    .system-chip strong {
      display: block;
      color: #fff;
      font-size: clamp(10px, 3.4cqw, 18px);
      font-weight: 900;
      line-height: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .compact-foot {
      position: absolute;
      left: 0;
      right: 0;
      bottom: 3.2%;
      height: 13%;
      border-top: 4px solid #001cff;
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: end;
      gap: 8px;
      padding: 0 3.2%;
      font-size: clamp(11px, 3.8cqw, 19px);
      font-weight: 800;
      line-height: 1;
    }

    .compact-dot {
      width: clamp(14px, 5.6cqw, 28px);
      aspect-ratio: 1;
      border-radius: 50%;
      background: #00ff47;
      box-shadow: 0 0 10px rgba(0, 255, 71, 0.55);
    }

    .weather-body {
      position: absolute;
      left: 5.5%;
      right: 5.5%;
      top: 21%;
      bottom: 19%;
      display: grid;
      grid-template-rows: auto auto 1fr;
      gap: 3%;
    }

    .weather-place {
      color: #00e7ef;
      font-size: clamp(16px, 5.4cqw, 28px);
      font-weight: 900;
      line-height: 1;
      text-shadow: 0 0 9px rgba(0, 231, 239, 0.35);
    }

    .weather-main {
      display: grid;
      grid-template-columns: 1fr auto;
      align-items: center;
      gap: 4%;
    }

    .weather-temp {
      color: #00e7ef;
      font-size: clamp(34px, 12cqw, 62px);
      font-weight: 900;
      line-height: 0.95;
      text-shadow: 0 0 12px rgba(0, 231, 239, 0.35);
    }

    .weather-icon {
      width: clamp(72px, 22cqw, 116px);
      height: clamp(54px, 17cqw, 88px);
      position: relative;
      filter: drop-shadow(0 0 10px rgba(255, 255, 255, 0.25));
    }

    .weather-icon::before,
    .weather-icon::after,
    .weather-icon span {
      content: "";
      position: absolute;
      background: #fff;
      border-radius: 999px;
    }

    .weather-icon::before {
      left: 5%;
      right: 5%;
      bottom: 10%;
      height: 38%;
    }

    .weather-icon::after {
      left: 30%;
      top: 4%;
      width: 42%;
      height: 68%;
    }

    .weather-icon span:first-child {
      left: 11%;
      top: 28%;
      width: 40%;
      height: 52%;
    }

    .weather-icon span:last-child {
      right: 10%;
      top: 35%;
      width: 34%;
      height: 44%;
    }

    .weather-desc {
      color: #fff;
      font-size: clamp(16px, 5.2cqw, 27px);
      font-weight: 850;
      line-height: 1.1;
    }

    .weather-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 2%;
      align-self: end;
    }

    .weather-tile {
      border: 1px solid #24313f;
      background: #05090d;
      padding: 5% 6%;
      min-height: 0;
    }

    .weather-tile span {
      display: block;
      color: #00e7ef;
      font-size: clamp(9px, 3cqw, 15px);
      font-weight: 800;
      line-height: 1;
      margin-bottom: 3px;
    }

    .weather-tile strong {
      display: block;
      color: #fff;
      font-size: clamp(12px, 4cqw, 21px);
      font-weight: 900;
      line-height: 1;
    }

    .network-body {
      position: absolute;
      left: 5.5%;
      right: 5.5%;
      top: 22%;
      bottom: 17%;
      display: grid;
      gap: 4%;
      align-content: start;
    }

    .network-primary {
      display: grid;
      gap: 2%;
    }

    .network-primary span,
    .network-tile span {
      color: #00ff47;
      font-size: clamp(11px, 3.5cqw, 18px);
      font-weight: 850;
      line-height: 1;
    }

    .network-primary strong {
      display: block;
      color: #fff;
      font-size: clamp(22px, 7.5cqw, 38px);
      font-weight: 900;
      line-height: 1;
      text-shadow: 0 0 8px rgba(255, 255, 255, 0.2);
    }

    .network-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 3%;
    }

    .network-tile {
      border: 1px solid #24313f;
      background: #05090d;
      padding: 5%;
      min-height: 0;
    }

    .network-tile strong {
      display: block;
      color: #fff;
      font-size: clamp(14px, 4.5cqw, 23px);
      font-weight: 900;
      line-height: 1.05;
      margin-top: 4px;
      word-break: break-word;
    }

    .network-status {
      color: #00ff47;
    }

    .controls {
      display: grid;
      gap: 12px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      position: sticky;
      top: 16px;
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
      touch-action: manipulation;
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

    @media (max-width: 900px) {
      main {
        width: min(100%, 720px);
      }

      .stage {
        grid-template-columns: 1fr;
      }

      .display {
        width: min(100%, 620px, calc(100vh - 270px));
      }

      .controls {
        position: static;
        grid-template-columns: 1fr;
      }

      .screen-grid {
        grid-template-columns: repeat(4, 1fr);
      }
    }

    @media (max-width: 680px) {
      body {
        padding: 12px;
        align-items: start;
      }

      .topbar {
        align-items: center;
        flex-direction: row;
      }

      h1 {
        font-size: 19px;
      }

      .status {
        font-size: 13px;
      }

      .stage {
        grid-template-columns: 1fr;
        gap: 10px;
      }

      .display-wrap {
        padding: 10px;
      }

      .display {
        width: min(100%, calc(100vh - 245px));
      }

      .controls {
        padding: 10px;
        gap: 10px;
      }

      .screen-grid {
        grid-template-columns: repeat(2, 1fr);
      }

      .nav-grid {
        grid-template-columns: repeat(3, 1fr);
      }

      button {
        min-height: 48px;
        font-size: 15px;
      }

      .metric {
        grid-template-columns: auto 1fr;
        align-items: baseline;
        gap: 10px;
        padding-top: 10px;
      }

      .network-body {
        top: 20%;
        bottom: 20%;
        gap: 2%;
      }

      .network-primary {
        gap: 1%;
      }

      .network-primary span,
      .network-tile span {
        font-size: clamp(8px, 3cqw, 12px);
      }

      .network-primary strong {
        font-size: clamp(20px, 7.2cqw, 30px);
      }

      .network-grid {
        gap: 2%;
      }

      .network-tile {
        padding: 3.5% 4%;
      }

      .network-tile strong {
        font-size: clamp(10px, 3.6cqw, 15px);
        margin-top: 3px;
      }
    }

    @media (max-width: 420px) {
      body {
        padding: 8px;
      }

      main {
        gap: 10px;
      }

      .topbar {
        gap: 10px;
      }

      h1 {
        font-size: 17px;
      }

      .status {
        font-size: 12px;
      }

      .display-wrap {
        padding: 8px;
      }

      .display {
        width: min(100%, calc(100vh - 260px));
      }

      .controls {
        border-radius: 6px;
      }

      .network-body {
        bottom: 21%;
      }

      .network-tile {
        padding: 3% 4%;
      }

      .network-tile strong {
        font-size: clamp(9px, 3.4cqw, 14px);
      }
    }

    @media (orientation: landscape) and (max-height: 620px) {
      body {
        place-items: start center;
      }

      main {
        width: min(100%, 900px);
      }

      .stage {
        grid-template-columns: minmax(280px, 1fr) minmax(200px, 230px);
      }

      .display {
        width: min(100%, calc(100vh - 120px));
      }

      button {
        min-height: 38px;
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

    function tempText(value) {
      const text = String(value ?? "").trim().replace(/(?:ºC|°C|C)$/u, "");
      return text + "ºC";
    }

    function renderHome(sys) {
      const tail = sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP";
      const tailOnline = sys.tailscale_online ? "#00ff47" : "#ff3b4f";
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
              <div class="readout" style="--readout-color:#00ff47">
                <span class="label">IP:</span>
                <span class="value">${escapeText(sys.local_ip)}</span>
              </div>
              <div class="readout compact" style="--readout-color:#dfe600">
                <span class="label">CPU:${escapeText(tempText(sys.cpu_temp))}</span>
              </div>
              <div class="readout compact" style="--readout-color:#dfe600">
                <span class="label">RAM:${Math.round(sys.ram_percent)}%</span>
              </div>
              <div class="readout compact" style="--readout-color:#00e7ef">
                <span class="label">Clima:${escapeText(tempText(sys.weather_temp))}</span>
              </div>
            </div>

            <div class="art-stack">
              <img class="berry" src="/logo.png" alt="">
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

    function percentStyle(value) {
      return Math.min(Math.max(Number(value) || 0, 0), 100) + "%";
    }

    function renderSystemScreen(sys) {
      const tail = sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP";
      const tailOnline = sys.tailscale_online ? "#00ff47" : "#ff3b4f";
      return `
        <div class="compact-display">
          <div class="compact-head">
            <span>System</span>
            <span>${nowText()}</span>
          </div>

          <div class="system-body">
            <div class="system-line" style="--metric-color:#dfe600">
              <div class="system-labels">
                <span class="name">CPU ${Math.round(sys.cpu_percent)}%</span>
                <span class="value">${escapeText(tempText(sys.cpu_temp))}</span>
              </div>
              <div class="system-bar"><div class="system-fill" style="--percent:${percentStyle(sys.cpu_percent)}"></div></div>
            </div>

            <div class="system-line" style="--metric-color:#00e7ef">
              <div class="system-labels">
                <span class="name">RAM ${Math.round(sys.ram_percent)}%</span>
                <span></span>
              </div>
              <div class="system-bar"><div class="system-fill" style="--percent:${percentStyle(sys.ram_percent)}"></div></div>
            </div>

            <div class="system-line" style="--metric-color:#00ff47">
              <div class="system-labels">
                <span class="name">DSK ${Math.round(sys.disk_percent)}%</span>
                <span></span>
              </div>
              <div class="system-bar"><div class="system-fill" style="--percent:${percentStyle(sys.disk_percent)}"></div></div>
            </div>

            <div class="system-bottom">
              <span>UP ${escapeText(sys.uptime)}</span>
              <span>L ${escapeText(sys.load_avg)}</span>
            </div>

            <div class="system-extra">
              <div class="system-chip"><span>PROC:</span><strong>${escapeText(sys.process_count)}</strong></div>
              <div class="system-chip"><span>NET:</span><strong style="color:${sys.internet_online ? "#00ff47" : "#ff3b4f"}">${sys.internet_online ? "OK" : "OFF"}</strong></div>
              <div class="system-chip"><span>IF:</span><strong>${escapeText(sys.network_interface)}</strong></div>
              <div class="system-chip"><span>LINKS:</span><strong>${escapeText(sys.network_up_interfaces)}</strong></div>
              <div class="system-chip"><span>RX:</span><strong>${escapeText(sys.network_rx)}</strong></div>
              <div class="system-chip"><span>TX:</span><strong>${escapeText(sys.network_tx)}</strong></div>
            </div>
          </div>

          <div class="compact-foot">
            <span>TS:${escapeText(tail)}</span>
            <span class="compact-dot" style="background:${tailOnline}"></span>
          </div>
        </div>
      `;
    }

    function renderWeatherScreen(sys) {
      const tail = sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP";
      const tailOnline = sys.tailscale_online ? "#00ff47" : "#ff3b4f";
      return `
        <div class="compact-display">
          <div class="compact-head">
            <span>Clima</span>
            <span>${nowText()}</span>
          </div>

          <div class="weather-body">
            <div class="weather-place">Concepcion</div>
            <div class="weather-main">
              <div>
                <div class="weather-temp">${escapeText(tempText(sys.weather_temp))}</div>
                <div class="weather-desc">${escapeText(sys.weather_desc)}</div>
              </div>
              <div class="weather-icon" aria-hidden="true"><span></span><span></span></div>
            </div>

            <div class="weather-grid">
              <div class="weather-tile"><span>Sensacion:</span><strong>${escapeText(tempText(sys.weather_feels_like))}</strong></div>
              <div class="weather-tile"><span>Humedad:</span><strong>${escapeText(sys.weather_humidity)}%</strong></div>
              <div class="weather-tile"><span>Viento:</span><strong>${escapeText(sys.weather_wind_kmph)} km/h</strong></div>
              <div class="weather-tile"><span>Lluvia:</span><strong>${escapeText(sys.weather_precip_mm)} mm</strong></div>
              <div class="weather-tile"><span>Presion:</span><strong>${escapeText(sys.weather_pressure_mb)} mb</strong></div>
            </div>
          </div>

          <div class="compact-foot">
            <span>TS:${escapeText(tail)}</span>
            <span class="compact-dot" style="background:${tailOnline}"></span>
          </div>
        </div>
      `;
    }

    function renderNetworkScreen(sys) {
      const tail = sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP";
      const tailOnline = sys.tailscale_online ? "#00ff47" : "#ff3b4f";
      const status = sys.tailscale_online ? "online" : "offline";
      return `
        <div class="compact-display">
          <div class="compact-head">
            <span>Network</span>
            <span>${nowText()}</span>
          </div>

          <div class="network-body">
            <div class="network-primary">
              <span>IP:</span>
              <strong>${escapeText(sys.local_ip)}</strong>
            </div>

            <div class="network-grid">
              <div class="network-tile"><span>Interface:</span><strong>${escapeText(sys.network_interface)}</strong></div>
              <div class="network-tile"><span>Status:</span><strong class="network-status" style="color:${tailOnline}">${status}</strong></div>
              <div class="network-tile"><span>Internet:</span><strong style="color:${sys.internet_online ? "#00ff47" : "#ff3b4f"}">${sys.internet_online ? "OK" : "OFF"}</strong></div>
              <div class="network-tile"><span>Tailscale:</span><strong>${escapeText(tail)}</strong></div>
              <div class="network-tile"><span>Links:</span><strong>${escapeText(sys.network_up_interfaces)}</strong></div>
              <div class="network-tile"><span>RX:</span><strong>${escapeText(sys.network_rx)}</strong></div>
              <div class="network-tile"><span>TX:</span><strong>${escapeText(sys.network_tx)}</strong></div>
            </div>
          </div>

          <div class="compact-foot">
            <span>TS:${escapeText(tail)}</span>
            <span class="compact-dot" style="background:${tailOnline}"></span>
          </div>
        </div>
      `;
    }

    function renderDetailScreen(state, sys) {
      const rowsByScreen = {
        network: [
          ["Local IP", sys.local_ip],
          ["Interface", sys.network_interface],
          ["Tailscale", sys.tailscale_ip],
          ["Status", sys.tailscale_online ? "online" : "offline"],
          ["Internet", sys.internet_online ? "OK" : "OFF"],
          ["RX", sys.network_rx],
          ["TX", sys.network_tx],
          ["Links", sys.network_up_interfaces]
        ],
        system: [
          ["CPU", Math.round(sys.cpu_percent) + "%"],
          ["CPU temp", tempText(sys.cpu_temp)],
          ["RAM", Math.round(sys.ram_percent) + "%"],
          ["Disco", Math.round(sys.disk_percent) + "%"],
          ["Uptime", sys.uptime],
          ["Load", sys.load_avg],
          ["Procesos", sys.process_count]
        ],
        weather: [
          ["Temp", tempText(sys.weather_temp)],
          ["Sensacion", tempText(sys.weather_feels_like)],
          ["Estado", sys.weather_desc],
          ["Humedad", sys.weather_humidity + "%"],
          ["Viento", sys.weather_wind_kmph + " km/h"],
          ["Lluvia", sys.weather_precip_mm + " mm"],
          ["Presion", sys.weather_pressure_mb + " mb"]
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
      if (state.screen === "home") {
        preview.innerHTML = renderHome(sys);
      } else if (state.screen === "network") {
        preview.innerHTML = renderNetworkScreen(sys);
      } else if (state.screen === "system") {
        preview.innerHTML = renderSystemScreen(sys);
      } else if (state.screen === "weather") {
        preview.innerHTML = renderWeatherScreen(sys);
      } else {
        preview.innerHTML = renderDetailScreen(state, sys);
      }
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
      systemText.textContent = "CPU " + tempText(sys.cpu_temp) + " / RAM " + Math.round(sys.ram_percent) + "%";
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


@app.get("/logo.png")
def logo_png():
    for path in (LOCAL_LOGO_PATH, RASPI_LOGO_PATH):
        if path.exists():
            return FileResponse(path)

    raise HTTPException(status_code=404, detail="Logo not found")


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
