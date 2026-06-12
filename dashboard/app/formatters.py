TEMPERATURE_SUFFIXES = ("\u00baC", "\u00b0C", "C")


def strip_temperature_unit(value):
    text = str(value).strip()
    for suffix in TEMPERATURE_SUFFIXES:
        if text.endswith(suffix):
            return text[: -len(suffix)]
    return text


def format_temperature(value):
    return f"{strip_temperature_unit(value)}\u00baC"


def format_bytes(value):
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{size:.0f}{unit}"
            return f"{size:.1f}{unit}"
        size /= 1024


def format_uptime(seconds):
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60

    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"
