import logging
from io import BytesIO
from datetime import datetime
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFont

from app.config import DISPLAY_HEIGHT, DISPLAY_WIDTH, LOCAL_LOGO_PATH, RASPI_LOGO_PATH
from app.formatters import strip_temperature_unit

logger = logging.getLogger(__name__)
_weather_icon_cache = {}


def load_logo():
    for path in (LOCAL_LOGO_PATH, RASPI_LOGO_PATH):
        if path.exists():
            logo = Image.open(path).convert("RGBA")
            logo.thumbnail((42, 42))
            return logo

    logo = Image.new("RGBA", (42, 42), (0, 0, 0, 0))
    draw = ImageDraw.Draw(logo)
    draw.ellipse((4, 4, 38, 38), fill=(220, 20, 60, 255))
    draw.ellipse((14, 9, 20, 15), fill=(255, 255, 255, 255))
    draw.ellipse((23, 9, 29, 15), fill=(255, 255, 255, 255))
    draw.rectangle((17, 18, 26, 33), fill=(45, 180, 80, 255))
    return logo


LOGO = load_logo()


def new_canvas():
    image = Image.new("RGB", (DISPLAY_WIDTH, DISPLAY_HEIGHT), "black")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    return image, draw, font


def draw_temperature(draw, x, y, value, font, fill):
    text = strip_temperature_unit(value)
    draw.text((x, y), text, font=font, fill=fill)
    bbox = draw.textbbox((x, y), text, font=font)
    degree_x = bbox[2] + 2
    degree_y = y + 1
    draw.ellipse((degree_x, degree_y, degree_x + 3, degree_y + 3), outline=fill)
    draw.text((degree_x + 5, y), "C", font=font, fill=fill)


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
            [(x + 9, y + 12), (x + 4, y + 21), (x + 10, y + 21), (x + 7, y + 27)],
            fill="yellow",
        )
    else:
        draw.ellipse((x, y + 5, x + 10, y + 14), fill="white")
        draw.ellipse((x + 6, y + 1, x + 18, y + 14), fill="white")
        draw.ellipse((x + 14, y + 5, x + 25, y + 14), fill="white")


def remove_icon_background(icon):
    icon = icon.convert("RGBA")
    width, height = icon.size
    pixels = icon.load()
    corners = [
        pixels[0, 0],
        pixels[width - 1, 0],
        pixels[0, height - 1],
        pixels[width - 1, height - 1],
    ]
    bg = tuple(sum(color[channel] for color in corners) // len(corners) for channel in range(3))

    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = pixels[x, y]
            distance = abs(red - bg[0]) + abs(green - bg[1]) + abs(blue - bg[2])
            if distance < 70:
                pixels[x, y] = (red, green, blue, 0)
            elif distance < 120:
                pixels[x, y] = (red, green, blue, min(alpha, (distance - 70) * 5))

    return icon


def load_weather_icon(url, size):
    if not url:
        return None

    cache_key = (url, size)
    if cache_key in _weather_icon_cache:
        return _weather_icon_cache[cache_key]

    try:
        with urlopen(url, timeout=2) as response:
            icon = Image.open(BytesIO(response.read())).convert("RGBA")
        icon = remove_icon_background(icon)
        icon.thumbnail(size, Image.Resampling.LANCZOS)
        _weather_icon_cache[cache_key] = icon
        return icon
    except Exception as exc:
        logger.warning("Weather icon load failed: %s", exc)
        _weather_icon_cache[cache_key] = None
        return None


def paste_weather_icon(image, draw, snapshot, x, y, size=(26, 26)):
    icon = load_weather_icon(snapshot.weather_icon_url, size)
    if icon:
        image.paste(icon, (x, y), icon)
        return

    draw_weather_icon(draw, snapshot.weather_desc, x, y)


def weather_icon_bytes(url, size=(96, 96)):
    icon = load_weather_icon(url, size)
    if not icon:
        return None

    buffer = BytesIO()
    icon.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def draw_header(draw, font, title, subtitle=None):
    now = datetime.now().strftime("%H:%M")
    draw.text((4, 4), title, font=font, fill="white")
    if subtitle:
        draw.text((4, 17), subtitle, font=font, fill="cyan")
    draw.text((92, 4), now, font=font, fill="white")
    draw.line((0, 31, DISPLAY_WIDTH, 31), fill="blue")


def draw_compact_header(draw, font, title):
    now = datetime.now().strftime("%H:%M")
    draw.text((4, 4), title, font=font, fill="white")
    draw.text((92, 4), now, font=font, fill="white")
    draw.line((0, 21, DISPLAY_WIDTH, 21), fill="blue")


def draw_footer(draw, font, snapshot):
    draw.line((0, 110, DISPLAY_WIDTH, 110), fill="blue")

    net_status = "OK" if snapshot.internet_online else "OFF"
    net_color = "green" if snapshot.internet_online else "red"

    draw.text((4, 116), f"NET:{net_status}", font=font, fill=net_color)
    draw.text((54, 116), f"UP:{snapshot.uptime}", font=font, fill="white")
    draw.ellipse((116, 116, 125, 125), fill=net_color)


def draw_home_footer(draw, font, snapshot):
    draw.line((0, 110, DISPLAY_WIDTH, 110), fill="blue")

    if snapshot.tailscale_ip != "No TS":
        draw.text((4, 116), f"TS:{snapshot.tailscale_ip}", font=font, fill="white")
    else:
        draw.text((4, 116), "TS:No IP", font=font, fill="red")

    dot_color = "green" if snapshot.tailscale_online else "red"
    draw.ellipse((116, 116, 125, 125), fill=dot_color)
