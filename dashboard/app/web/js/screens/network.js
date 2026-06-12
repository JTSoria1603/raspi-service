import { escapeText, nowText } from "../formatters.js";
import { tailInfo } from "./shared.js";

export function renderNetworkScreen(sys) {
  const { tail, tailOnline } = tailInfo(sys);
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
          <div class="network-tile"><span>Internet:</span><strong style="color:${sys.internet_online ? "var(--screen-green)" : "var(--red)"}">${sys.internet_online ? "OK" : "OFF"}</strong></div>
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
