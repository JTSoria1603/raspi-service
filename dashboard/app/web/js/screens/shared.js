export function tailInfo(sys) {
  return {
    tail: sys.tailscale_ip && sys.tailscale_ip !== "No TS" ? sys.tailscale_ip : "No IP",
    tailOnline: sys.tailscale_online ? "var(--screen-green)" : "var(--red)"
  };
}
