import { escapeText, tempText } from "../formatters.js";

export function renderDetailScreen(state, sys) {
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
