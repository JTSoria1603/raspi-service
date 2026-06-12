import socket
import subprocess
import time

from app.cache import cached

try:
    import psutil
except ImportError:
    psutil = None


LOCAL_IP_TTL_SECONDS = 10
NETWORK_TTL_SECONDS = 3
INTERNET_TTL_SECONDS = 5
_internet_cache = None
_internet_cache_at = 0


def get_ip():
    def load():
        ip = subprocess.check_output("hostname -I", shell=True).decode().strip()
        return ip.split()[0]

    return cached("local_ip", LOCAL_IP_TTL_SECONDS, "No IP", load)


def get_network_interface():
    if psutil is None:
        return "--"

    def load():
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()
        for name, stat in stats.items():
            if name == "lo" or not stat.isup:
                continue

            for addr in addrs.get(name, []):
                if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                    return name

        return "--"

    return cached("network_interface", NETWORK_TTL_SECONDS, "--", load)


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

    def load():
        counters = psutil.net_io_counters()
        return format_bytes(counters.bytes_recv), format_bytes(counters.bytes_sent)

    return cached("network_totals", NETWORK_TTL_SECONDS, ("--", "--"), load)


def get_up_interface_count():
    if psutil is None:
        return 0

    def load():
        return sum(
            1
            for name, stat in psutil.net_if_stats().items()
            if name != "lo" and stat.isup
        )

    return cached("up_interface_count", NETWORK_TTL_SECONDS, 0, load)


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
