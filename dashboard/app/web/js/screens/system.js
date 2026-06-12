import { escapeText, nowText, percentStyle, tempText } from "../formatters.js";
import { tailInfo } from "./shared.js";

export function renderSystemScreen(sys) {
  const { tail, tailOnline } = tailInfo(sys);
  return `
    <div class="compact-display">
      <div class="compact-head">
        <span>System</span>
        <span>${nowText()}</span>
      </div>

      <div class="system-body">
        <div class="system-line" style="--metric-color:var(--screen-yellow)">
          <div class="system-labels">
            <span class="name">CPU ${Math.round(sys.cpu_percent)}%</span>
            <span class="value">${escapeText(tempText(sys.cpu_temp))}</span>
          </div>
          <div class="system-bar"><div class="system-fill" style="--percent:${percentStyle(sys.cpu_percent)}"></div></div>
        </div>

        <div class="system-line" style="--metric-color:var(--screen-cyan)">
          <div class="system-labels">
            <span class="name">RAM ${Math.round(sys.ram_percent)}%</span>
            <span></span>
          </div>
          <div class="system-bar"><div class="system-fill" style="--percent:${percentStyle(sys.ram_percent)}"></div></div>
        </div>

        <div class="system-line" style="--metric-color:var(--screen-green)">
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
          <div class="system-chip"><span>NET:</span><strong style="color:${sys.internet_online ? "var(--screen-green)" : "var(--red)"}">${sys.internet_online ? "OK" : "OFF"}</strong></div>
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
