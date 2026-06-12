import { api, loadPublicConfig } from "./js/api.js";
import { renderMirror } from "./js/renderer.js";

const screens = document.getElementById("screens");
const statusText = document.getElementById("status");
const dot = document.getElementById("dot");
const preview = document.getElementById("preview");
const themeButtons = {
  dark: document.getElementById("theme-dark"),
  light: document.getElementById("theme-light")
};

let publicConfig = {
  weather_display_name: "Concepcion",
  refresh_seconds: 3
};

async function loadState() {
  const state = await api("/state");
  renderScreens(state);
  applyTheme(state.theme);
  dot.classList.toggle("on", state.display_enabled);
  statusText.textContent = state.display_enabled ? "display on" : "mirror";

  const sys = await api("/system");
  renderMirror(preview, state, sys, publicConfig);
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

async function setTheme(theme) {
  await api("/theme/" + theme, { method: "POST" });
  await loadState();
}

function applyTheme(theme) {
  const currentTheme = theme === "light" ? "light" : "dark";
  document.documentElement.dataset.theme = currentTheme;
  Object.entries(themeButtons).forEach(([name, button]) => {
    button.classList.toggle("active", name === currentTheme);
  });
}

async function tick() {
  try {
    await loadState();
  } catch (error) {
    statusText.textContent = "offline";
    dot.classList.remove("on");
  }
}

async function start() {
  publicConfig = await loadPublicConfig();
  await tick();
  const intervalMs = Math.max(1000, Number(publicConfig.refresh_seconds || 3) * 1000);
  setInterval(tick, intervalMs);
}

window.nav = nav;
window.refresh = refresh;
window.setTheme = setTheme;

start();
