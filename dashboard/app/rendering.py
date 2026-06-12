from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from app.config import DISPLAY_HEIGHT, DISPLAY_WIDTH, LOCAL_LOGO_PATH, RASPI_LOGO_PATH
from app.formatters import strip_temperature_unit
from app.weather_icons import load_weather_icon


TFT_PALETTES = {
    "dark": {
        "background": "black",
        "text": "white",
        "muted": "white",
        "cyan": "cyan",
        "green": "green",
        "yellow": "yellow",
        "red": "red",
        "blue": "blue",
        "bar_outline": "white",
        "icon_cloud": "white",
        "icon_sun": "yellow",
        "icon_rain": "cyan",
    },
    "light": {
        "background": "#f8fbff",
        "text": "#071116",
        "muted": "#334155",
        "cyan": "#008ca3",
        "green": "#008c2f",
        "yellow": "#a38f00",
        "red": "#d00032",
        "blue": "#0038ff",
        "bar_outline": "#071116",
        "icon_cloud": "#475569",
        "icon_sun": "#f5b700",
        "icon_rain": "#008ca3",
    },
}


def theme_color(theme, name):
    return TFT_PALETTES.get(theme, TFT_PALETTES["dark"]).get(name, name)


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


def new_canvas(theme="dark"):
    image = Image.new("RGB", (DISPLAY_WIDTH, DISPLAY_HEIGHT), theme_color(theme, "background"))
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


def draw_weather_icon(draw, weather_text, x, y, theme="dark"):
    weather_text = weather_text.lower()
    cloud = theme_color(theme, "icon_cloud")
    sun = theme_color(theme, "icon_sun")
    rain = theme_color(theme, "icon_rain")

    if "sun" in weather_text or "clear" in weather_text:
        draw.ellipse((x + 3, y + 3, x + 13, y + 13), fill=sun)
    elif "rain" in weather_text or "drizzle" in weather_text:
        draw.ellipse((x, y + 3, x + 10, y + 11), fill=cloud)
        draw.ellipse((x + 6, y, x + 18, y + 12), fill=cloud)
        draw.line((x + 5, y + 14, x + 3, y + 18), fill=rain)
        draw.line((x + 12, y + 14, x + 10, y + 18), fill=rain)
    elif "thunder" in weather_text:
        draw.ellipse((x, y + 3, x + 18, y + 12), fill=cloud)
        draw.polygon(
            [(x + 9, y + 12), (x + 4, y + 21), (x + 10, y + 21), (x + 7, y + 27)],
            fill=sun,
        )
    else:
        draw.ellipse((x, y + 5, x + 10, y + 14), fill=cloud)
        draw.ellipse((x + 6, y + 1, x + 18, y + 14), fill=cloud)
        draw.ellipse((x + 14, y + 5, x + 25, y + 14), fill=cloud)


def paste_weather_icon(image, draw, snapshot, x, y, size=(26, 26), theme="dark"):
    icon = load_weather_icon(snapshot.weather_icon_url, size)
    if icon:
        image.paste(icon, (x, y), icon)
        return

    draw_weather_icon(draw, snapshot.weather_desc, x, y, theme)


def draw_header(draw, font, title, subtitle=None, theme="dark"):
    now = datetime.now().strftime("%H:%M")
    draw.text((4, 4), title, font=font, fill=theme_color(theme, "text"))
    if subtitle:
        draw.text((4, 17), subtitle, font=font, fill=theme_color(theme, "cyan"))
    draw.text((92, 4), now, font=font, fill=theme_color(theme, "text"))
    draw.line((0, 31, DISPLAY_WIDTH, 31), fill=theme_color(theme, "blue"))


def draw_compact_header(draw, font, title, theme="dark"):
    now = datetime.now().strftime("%H:%M")
    draw.text((4, 4), title, font=font, fill=theme_color(theme, "text"))
    draw.text((92, 4), now, font=font, fill=theme_color(theme, "text"))
    draw.line((0, 21, DISPLAY_WIDTH, 21), fill=theme_color(theme, "blue"))


def draw_footer(draw, font, snapshot, theme="dark"):
    draw.line((0, 110, DISPLAY_WIDTH, 110), fill=theme_color(theme, "blue"))

    net_status = "OK" if snapshot.internet_online else "OFF"
    net_color = theme_color(theme, "green" if snapshot.internet_online else "red")

    draw.text((4, 116), f"NET:{net_status}", font=font, fill=net_color)
    draw.text((54, 116), f"UP:{snapshot.uptime}", font=font, fill=theme_color(theme, "text"))
    draw.ellipse((116, 116, 125, 125), fill=net_color)


def draw_home_footer(draw, font, snapshot, theme="dark"):
    draw.line((0, 110, DISPLAY_WIDTH, 110), fill=theme_color(theme, "blue"))

    if snapshot.tailscale_ip != "No TS":
        draw.text((4, 116), f"TS:{snapshot.tailscale_ip}", font=font, fill=theme_color(theme, "text"))
    else:
        draw.text((4, 116), "TS:No IP", font=font, fill=theme_color(theme, "red"))

    dot_color = theme_color(theme, "green" if snapshot.tailscale_online else "red")
    draw.ellipse((116, 116, 125, 125), fill=dot_color)
