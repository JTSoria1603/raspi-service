import time
import subprocess
from datetime import datetime

import board
import digitalio
import psutil
import requests
from PIL import Image, ImageDraw, ImageFont
from adafruit_rgb_display import st7735


# -------------------------
# Display
# -------------------------

cs_pin = digitalio.DigitalInOut(board.CE0)
dc_pin = digitalio.DigitalInOut(board.D25)
reset_pin = digitalio.DigitalInOut(board.D24)

display = st7735.ST7735R(
    board.SPI(),
    cs=cs_pin,
    dc=dc_pin,
    rst=reset_pin,
    width=128,
    height=128,
    rotation=270,
    x_offset=2,
    y_offset=3,
    baudrate=24000000,
)


# -------------------------
# Logo
# -------------------------

logo = Image.open(
    "/home/tomy/test-touchscreen/images/rasp-logo2-transparent.png"
).convert("RGBA")

logo.thumbnail((42, 42))


# -------------------------
# System info
# -------------------------

def get_ip():
    try:
        ip = subprocess.check_output(
            "hostname -I",
            shell=True
        ).decode().strip()

        return ip.split()[0]
    except Exception:
        return "No IP"


def get_tailscale_ip():
    try:
        ip = subprocess.check_output(
            ["tailscale", "ip", "-4"],
            stderr=subprocess.DEVNULL
        ).decode().strip()

        if ip:
            return ip

        return "No TS"

    except Exception:
        return "No TS"


def is_tailscale_online():
    try:
        result = subprocess.run(
            ["tailscale", "status"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2
        )

        return result.returncode == 0

    except Exception:
        return False


def get_cpu_temp():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as f:
            temp = int(f.read()) / 1000

        return f"{temp:.1f}C"

    except Exception:
        return "--.-C"


def get_weather():
    try:
        data = requests.get(
            "https://wttr.in/Concepcion,Tucuman,Argentina?format=j1",
            timeout=5
        ).json()

        current = data["current_condition"][0]

        temp = current["temp_C"]
        desc = current["weatherDesc"][0]["value"]

        return temp, desc

    except Exception:
        return "--", "unknown"


# -------------------------
# Weather icon small
# -------------------------

def draw_weather_icon(draw, weather_text, x, y):
    weather_text = weather_text.lower()

    if "sun" in weather_text or "clear" in weather_text:
        draw.ellipse((x + 3, y + 3, x + 13, y + 13), fill="yellow")

    elif "rain" in weather_text or "drizzle" in weather_text:
        draw.ellipse((x, y + 3, x + 10, y + 11), fill="white")
        draw.ellipse((x + 6, y, x + 18, y + 12), fill="white")
        draw.line((x + 5, y + 14, x + 3, y + 18), fill="cyan")
        draw.line((x + 12, y + 14, x + 10, y + 18), fill="cyan")

    elif "thunder" in weather_text:
        draw.ellipse((x, y + 3, x + 18, y + 12), fill="white")
        draw.polygon(
            [
                (x + 9, y + 12),
                (x + 4, y + 21),
                (x + 10, y + 21),
                (x + 7, y + 27),
            ],
            fill="yellow"
        )

    else:
        draw.ellipse((x, y + 5, x + 10, y + 14), fill="white")
        draw.ellipse((x + 6, y + 1, x + 18, y + 14), fill="white")
        draw.ellipse((x + 14, y + 5, x + 25, y + 14), fill="white")


# -------------------------
# Dashboard
# -------------------------

def draw_dashboard():
    image = Image.new("RGB", (128, 128), "black")
    draw = ImageDraw.Draw(image)

    font = ImageFont.load_default()

    local_ip = get_ip()
    tailscale_ip = get_tailscale_ip()
    tailscale_online = is_tailscale_online()

    cpu_temp = get_cpu_temp()
    ram = psutil.virtual_memory().percent
    weather_temp, weather_desc = get_weather()

    now = datetime.now().strftime("%H:%M")

    # Header
    draw.text((4, 4), "Bienvenido", font=font, fill="white")
    draw.text((4, 17), "Tomy", font=font, fill="cyan")

    # Hora arriba a la derecha
    draw.text((92, 4), now, font=font, fill="white")

    draw.line((0, 31, 128, 31), fill="blue")

    # Info izquierda
    draw.text((4, 40), "IP:", font=font, fill="green")
    draw.text((28, 40), local_ip, font=font, fill="white")

    draw.text((4, 58), f"CPU:{cpu_temp}", font=font, fill="yellow")
    draw.text((4, 74), f"RAM:{ram:.0f}%", font=font, fill="yellow")

    draw.text((4, 94), f"Clima:{weather_temp}C", font=font, fill="cyan")
    draw_weather_icon(draw, weather_desc, x=73, y=91)

    # Logo derecha
    image.paste(logo, (86, 45), logo)

    # Footer con IP Tailscale
    draw.line((0, 110, 128, 110), fill="blue")

    if tailscale_ip != "No TS":
        draw.text((4, 116), f"TS:{tailscale_ip}", font=font, fill="white")
    else:
        draw.text((4, 116), "TS:No IP", font=font, fill="red")

    # Indicador Tailscale derecha
    dot_color = "green" if tailscale_online else "red"
    draw.ellipse((116, 116, 125, 125), fill=dot_color)

    display.image(image)


# -------------------------
# Main loop
# -------------------------

while True:
    draw_dashboard()
    time.sleep(1)
