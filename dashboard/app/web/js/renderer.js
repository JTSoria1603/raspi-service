import { renderDetailScreen } from "./screens/detail.js";
import { renderHome } from "./screens/home.js";
import { renderNetworkScreen } from "./screens/network.js";
import { renderSystemScreen } from "./screens/system.js";
import { renderWeatherScreen } from "./screens/weather.js";

export function renderMirror(preview, state, sys, config) {
  if (state.screen === "home") {
    preview.innerHTML = renderHome(sys);
  } else if (state.screen === "network") {
    preview.innerHTML = renderNetworkScreen(sys);
  } else if (state.screen === "system") {
    preview.innerHTML = renderSystemScreen(sys);
  } else if (state.screen === "weather") {
    preview.innerHTML = renderWeatherScreen(sys, config);
  } else {
    preview.innerHTML = renderDetailScreen(state, sys);
  }
}
