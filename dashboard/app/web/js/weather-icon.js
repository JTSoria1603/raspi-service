import { escapeText } from "./formatters.js";

export function renderWeatherIcon(sys) {
  if (sys.weather_icon_url) {
    const cacheKey = encodeURIComponent(sys.weather_code || sys.weather_desc || "weather");
    return `<img class="weather-api-icon" src="/weather/icon.png?size=128&v=${cacheKey}" alt="">`;
  }

  const iconClass = weatherIconClass(sys.weather_desc);
  return `<div class="weather-icon ${iconClass}" aria-hidden="true"><span></span><span></span><i></i></div>`;
}

function weatherIconClass(description) {
  const text = String(description ?? "").toLowerCase();
  if (text.includes("thunder") || text.includes("storm")) {
    return "thunder";
  }
  if (text.includes("rain") || text.includes("drizzle") || text.includes("shower")) {
    return "rain";
  }
  if (text.includes("sun") || text.includes("clear")) {
    return "sun";
  }
  return "cloudy";
}
