from typing import List, Optional

from pydantic import BaseModel


class HealthResponse(BaseModel):
    ok: bool


class PublicConfigResponse(BaseModel):
    weather_display_name: str
    refresh_seconds: float


class DashboardStateResponse(BaseModel):
    screen: str
    available_screens: List[str]
    display_enabled: bool
    display_error: Optional[str]
    last_render_at: Optional[str]
    render_count: int
    theme: str


class SystemSnapshotResponse(BaseModel):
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


class DebugSnapshotResponse(DashboardStateResponse):
    snapshot: Optional[SystemSnapshotResponse]
