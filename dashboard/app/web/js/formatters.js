export function escapeText(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  }[char]));
}

export function nowText() {
  return new Intl.DateTimeFormat("es-AR", {
    hour: "2-digit",
    minute: "2-digit",
    hour12: false
  }).format(new Date());
}

export function tempText(value) {
  const text = String(value ?? "").trim().replace(/(?:\u00baC|\u00b0C|C)$/u, "");
  return text + "\u00baC";
}

export function percentStyle(value) {
  return Math.min(Math.max(Number(value) || 0, 0), 100) + "%";
}
