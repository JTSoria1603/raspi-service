from dataclasses import asdict, dataclass

from app.probes.network import (
    get_ip,
    get_network_interface,
    get_network_totals,
    get_up_interface_count,
    is_internet_online,
)
from app.probes.system import (
    get_cpu_percent,
    get_cpu_temp,
    get_disk_percent,
    get_load_avg,
    get_process_count,
    get_ram_percent,
    get_uptime,
)
from app.probes.tailscale import get_tailscale_ip, is_tailscale_online
from app.probes.weather import get_weather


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
    weather_code: str
    weather_icon_url: str
    weather_humidity: str
    weather_wind_kmph: str
    weather_precip_mm: str
    weather_pressure_mb: str
    weather_observed_at: str

    def to_dict(self):
        return asdict(self)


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
        weather_code=weather["code"],
        weather_icon_url=weather["icon_url"],
        weather_humidity=weather["humidity"],
        weather_wind_kmph=weather["wind_kmph"],
        weather_precip_mm=weather["precip_mm"],
        weather_pressure_mb=weather["pressure_mb"],
        weather_observed_at=weather["observed_at"],
    )
