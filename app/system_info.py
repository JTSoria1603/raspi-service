import subprocess
import time
from dataclasses import asdict, dataclass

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


@dataclass(frozen=True)
class SystemSnapshot:
    local_ip: str
    tailscale_ip: str
    tailscale_online: bool
    cpu_temp: str
    ram_percent: float
    weather_temp: str
    weather_desc: str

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


def get_weather():
    global _weather_cache, _weather_cache_at

    now = time.monotonic()
    if _weather_cache and now - _weather_cache_at < WEATHER_TTL_SECONDS:
        return _weather_cache

    if requests is None:
        return "--", "unknown"

    try:
        data = requests.get(
            "https://wttr.in/Concepcion,Tucuman,Argentina?format=j1",
            timeout=5,
        ).json()

        current = data["current_condition"][0]
        _weather_cache = current["temp_C"], current["weatherDesc"][0]["value"]
        _weather_cache_at = now
        return _weather_cache
    except Exception:
        if _weather_cache:
            return _weather_cache
        return "--", "unknown"


def get_system_snapshot():
    weather_temp, weather_desc = get_weather()

    return SystemSnapshot(
        local_ip=get_ip(),
        tailscale_ip=get_tailscale_ip(),
        tailscale_online=is_tailscale_online(),
        cpu_temp=get_cpu_temp(),
        ram_percent=get_ram_percent(),
        weather_temp=weather_temp,
        weather_desc=weather_desc,
    )
