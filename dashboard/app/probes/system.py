import time
from pathlib import Path

from app.cache import cached

try:
    import psutil
except ImportError:
    psutil = None


DISK_TTL_SECONDS = 5
LOAD_TTL_SECONDS = 3
PROCESS_TTL_SECONDS = 5


def get_cpu_temp():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as file:
            temp = int(file.read()) / 1000
        return f"{temp:.1f}C"
    except Exception:
        return "--.-C"


def get_ram_percent():
    if psutil is None:
        return 0.0

    try:
        return float(psutil.virtual_memory().percent)
    except Exception:
        return 0.0


def get_cpu_percent():
    if psutil is None:
        return 0.0

    try:
        return float(psutil.cpu_percent(interval=None))
    except Exception:
        return 0.0


def get_disk_percent():
    if psutil is None:
        return 0.0

    def load():
        return float(psutil.disk_usage("/").percent)

    return cached("disk_percent", DISK_TTL_SECONDS, 0.0, load)


def format_uptime(seconds):
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60

    if days:
        return f"{days}d {hours}h"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def get_uptime():
    try:
        if psutil is not None:
            seconds = int(time.time() - psutil.boot_time())
            return format_uptime(seconds)

        uptime_path = Path("/proc/uptime")
        seconds = int(float(uptime_path.read_text().split()[0]))
        return format_uptime(seconds)
    except Exception:
        return "--"


def get_load_avg():
    def load():
        load1, load5, _load15 = psutil.getloadavg() if psutil is not None else (0, 0, 0)
        return f"{load1:.2f}/{load5:.2f}"

    return cached("load_avg", LOAD_TTL_SECONDS, "--", load)


def get_process_count():
    if psutil is None:
        return 0

    def load():
        return len(psutil.pids())

    return cached("process_count", PROCESS_TTL_SECONDS, 0, load)
