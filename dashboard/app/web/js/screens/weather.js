import { escapeText, nowText, tempText } from "../formatters.js";
import { renderWeatherIcon } from "../weather-icon.js";
import { tailInfo } from "./shared.js";

export function renderWeatherScreen(sys, config) {
  const { tail, tailOnline } = tailInfo(sys);
  return `
    <div class="compact-display">
      <div class="compact-head">
        <span>Clima</span>
        <span>${nowText()}</span>
      </div>

      <div class="weather-body">
        <div class="weather-place">${escapeText(config.weather_display_name)}</div>
        <div class="weather-main">
          <div>
            <div class="weather-temp">${escapeText(tempText(sys.weather_temp))}</div>
            <div class="weather-desc">${escapeText(sys.weather_desc)}</div>
          </div>
          ${renderWeatherIcon(sys)}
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
