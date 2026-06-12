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

    return SystemSnapshot(
        local_ip=get_ip(),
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
