import socket
import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

try:
    import requests
except ImportError:
    requests = None


WEATHER_TTL_SECONDS = 600
_weather_cache = None
_weather_cache_at = 0
INTERNET_TTL_SECONDS = 5
_internet_cache = None
_internet_cache_at = 0

UNKNOWN_WEATHER = {
    "temp": "--",
    "feels_like": "--",
    "desc": "unknown",
    "humidity": "--",
    "wind_kmph": "--",
    "precip_mm": "--",
    "pressure_mb": "--",
    "observed_at": "--",
}


@dataclass(frozen=True)
class SystemSnapshot:
    local_ip: str
    network_interface: str
    network_rx: str
    network_tx: str
    network_up_interfaces: int
    internet_online: bool
    tailscale_ip: str
    tailscale_online: bool
    cpu_percent: float
    cpu_temp: str
    ram_percent: float
    disk_percent: float
    uptime: str
    load_avg: str
    process_count: int
    weather_temp: str
    weather_feels_like: str
    weather_desc: str
    weather_humidity: str
    weather_wind_kmph: str
    weather_precip_mm: str
    weather_pressure_mb: str
    weather_observed_at: str

    def to_dict(self):
        return asdict(self)


def get_ip():
    try:
        ip = subprocess.check_output("hostname -I", shell=True).decode().strip()
        return ip.split()[0]
    except Exception:
        return "No IP"


def get_network_interface():
    if psutil is None:
        return "--"

    try:
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()
        for name, stat in stats.items():
            if name == "lo" or not stat.isup:
                continue

            for addr in addrs.get(name, []):
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    return name
    except Exception:
        return "--"

    return "--"


def format_bytes(value):
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(value)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{size:.0f}{unit}"
            return f"{size:.1f}{unit}"
        size /= 1024


def get_network_totals():
    if psutil is None:
        return "--", "--"

    try:
        counters = psutil.net_io_counters()
        return format_bytes(counters.bytes_recv), format_bytes(counters.bytes_sent)
    except Exception:
        return "--", "--"


def get_up_interface_count():
    if psutil is None:
        return 0

    try:
        return sum(
            1
            for name, stat in psutil.net_if_stats().items()
            if name != "lo" and stat.isup
        )
    except Exception:
        return 0


def is_internet_online():
    global _internet_cache, _internet_cache_at

    now = time.monotonic()
    if _internet_cache is not None and now - _internet_cache_at < INTERNET_TTL_SECONDS:
        return _internet_cache

    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=1):
            _internet_cache = True
    except Exception:
        _internet_cache = False

    _internet_cache_at = now
    return _internet_cache


def get_tailscale_ip():
    try:
        ip = subprocess.check_output(
            ["tailscale", "ip", "-4"],
            stderr=subprocess.DEVNULL,
        ).decode().strip()

        return ip or "No TS"
    except Exception:
        return "No TS"


def is_tailscale_online():
    try:
        result = subprocess.run(
            ["tailscale", "status"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return result.returncode == 0
    except Exception:
        return False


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

    try:
        return float(psutil.disk_usage("/").percent)
    except Exception:
        return 0.0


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
    try:
        load1, load5, _load15 = psutil.getloadavg() if psutil is not None else (0, 0, 0)
        return f"{load1:.2f}/{load5:.2f}"
    except Exception:
        return "--"


def get_process_count():
    if psutil is None:
        return 0

    try:
        return len(psutil.pids())
    except Exception:
        return 0


def get_weather():
    global _weather_cache, _weather_cache_at

    now = time.monotonic()
    if _weather_cache and now - _weather_cache_at < WEATHER_TTL_SECONDS:
        return _weather_cache

    if requests is None:
        return UNKNOWN_WEATHER

    try:
        data = requests.get(
            "https://wttr.in/Concepcion,Tucuman,Argentina?format=j1",
            timeout=5,
        ).json()

        current = data["current_condition"][0]
        _weather_cache = {
            "temp": current.get("temp_C", "--"),
            "feels_like": current.get("FeelsLikeC", "--"),
            "desc": current.get("weatherDesc", [{"value": "unknown"}])[0].get("value", "unknown"),
            "humidity": current.get("humidity", "--"),
            "wind_kmph": current.get("windspeedKmph", "--"),
            "precip_mm": current.get("precipMM", "--"),
            "pressure_mb": current.get("pressure", "--"),
            "observed_at": current.get("localObsDateTime", "--"),
        }
        _weather_cache_at = now
        return _weather_cache
    except Exception:
        if _weather_cache:
            return _weather_cache
        return UNKNOWN_WEATHER


def get_system_snapshot():
    weather = get_weather()
    network_rx, network_tx = get_network_totals()

    return SystemSnapshot(
        local_ip=get_ip(),
        network_interface=get_network_interface(),
        network_rx=network_rx,
        network_tx=network_tx,
        network_up_interfaces=get_up_interface_count(),
        internet_online=is_internet_online(),
        tailscale_ip=get_tailscale_ip(),
        tailscale_online=is_tailscale_online(),
        cpu_percent=get_cpu_percent(),
        cpu_temp=get_cpu_temp(),
        ram_percent=get_ram_percent(),
        disk_percent=get_disk_percent(),
        uptime=get_uptime(),
        load_avg=get_load_avg(),
        process_count=get_process_count(),
        weather_temp=weather["temp"],
        weather_feels_like=weather["feels_like"],
        weather_desc=weather["desc"],
        weather_humidity=weather["humidity"],
        weather_wind_kmph=weather["wind_kmph"],
        weather_precip_mm=weather["precip_mm"],
        weather_pressure_mb=weather["pressure_mb"],
        weather_observed_at=weather["observed_at"],
    )
