    const screens = document.getElementById("screens");
    const statusText = document.getElementById("status");
    const dot = document.getElementById("dot");
    let publicConfig = {
      weather_display_name: "Concepcion",
      refresh_seconds: 3
    };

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
      const text = String(value ?? "").trim().replace(/(?:\u00baC|\u00b0C|C)$/u, "");
      return text + "\u00baC";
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
            <div class="weather-place">${escapeText(publicConfig.weather_display_name)}</div>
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

    function renderWeatherIcon(sys) {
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
              <div class="network-tile network-mobile-hide"><span>Status:</span><strong class="network-status" style="color:${tailOnline}">${status}</strong></div>
              <div class="network-tile"><span>Internet:</span><strong style="color:${sys.internet_online ? "#00ff47" : "#ff3b4f"}">${sys.internet_online ? "OK" : "OFF"}</strong></div>
              <div class="network-tile"><span>Tailscale:</span><strong>${escapeText(tail)}</strong></div>
              <div class="network-tile network-mobile-hide"><span>Links:</span><strong>${escapeText(sys.network_up_interfaces)}</strong></div>
              <div class="network-tile"><span>RX:</span><strong>${escapeText(sys.network_rx)}</strong></div>
              <div class="network-tile network-mobile-hide"><span>TX:</span><strong>${escapeText(sys.network_tx)}</strong></div>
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
      const sys = await api("/system");
      renderMirror(state, sys);
      return state;
    }

    async function loadConfig() {
      try {
        publicConfig = await api("/config");
      } catch (error) {
        publicConfig = {
          weather_display_name: "Concepcion",
          refresh_seconds: 3
        };
      }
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

    loadConfig().then(() => {
      tick();
      const intervalMs = Math.max(1000, Number(publicConfig.refresh_seconds || 3) * 1000);
      setInterval(tick, intervalMs);
    });
