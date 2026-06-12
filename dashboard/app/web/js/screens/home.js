import { escapeText, nowText, tempText } from "../formatters.js";
import { renderWeatherIcon } from "../weather-icon.js";
import { tailInfo } from "./shared.js";

export function renderHome(sys) {
  const { tail, tailOnline } = tailInfo(sys);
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
          <div class="home-weather-art">${renderWeatherIcon(sys)}</div>
        </div>
      </div>

      <div class="screen-foot">
        <div class="tail-ip">TS:${escapeText(tail)}</div>
        <div class="tail-dot" style="background:${tailOnline}"></div>
      </div>
    </div>
  `;
}
