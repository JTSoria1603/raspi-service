from io import BytesIO
from urllib.request import urlopen

from PIL import Image

from app.cache import cached


WEATHER_ICON_TTL_SECONDS = 21600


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

    def load():
        with urlopen(url, timeout=2) as response:
            icon = Image.open(BytesIO(response.read())).convert("RGBA")
        icon = remove_icon_background(icon)
        icon.thumbnail(size, Image.Resampling.LANCZOS)
        return icon

    return cached(("weather_icon", url, size), WEATHER_ICON_TTL_SECONDS, None, load)


def weather_icon_bytes(url, size=(96, 96)):
    icon = load_weather_icon(url, size)
    if not icon:
        return None

    buffer = BytesIO()
    icon.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer
