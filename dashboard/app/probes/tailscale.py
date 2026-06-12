import subprocess

from app.cache import cached


TAILSCALE_TTL_SECONDS = 10


def get_tailscale_ip():
    def load():
        ip = subprocess.check_output(
            ["tailscale", "ip", "-4"],
            stderr=subprocess.DEVNULL,
        ).decode().strip()

        return ip or "No TS"

    return cached("tailscale_ip", TAILSCALE_TTL_SECONDS, "No TS", load)


def is_tailscale_online():
    def load():
        result = subprocess.run(
            ["tailscale", "status"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return result.returncode == 0

    return cached("tailscale_online", TAILSCALE_TTL_SECONDS, False, load)
