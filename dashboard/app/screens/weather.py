from app.config import WEATHER_DISPLAY_NAME
from app.rendering import (
    draw_compact_header,
    draw_footer,
    draw_temperature,
    new_canvas,
    paste_weather_icon,
)


def render(snapshot):
    image, draw, font = new_canvas()

    draw_compact_header(draw, font, "Clima")
    draw.text((4, 27), WEATHER_DISPLAY_NAME[:20], font=font, fill="cyan")

    draw_temperature(draw, 4, 43, snapshot.weather_temp, font, "cyan")
    draw_temperature(draw, 50, 43, f"ST:{snapshot.weather_feels_like}", font, "white")
    paste_weather_icon(image, draw, snapshot, x=94, y=38, size=(30, 24))

    draw.text((4, 62), snapshot.weather_desc[:20], font=font, fill="white")

    draw.text((4, 80), f"HUM:{snapshot.weather_humidity}%", font=font, fill="yellow")
    draw.text((70, 80), f"V:{snapshot.weather_wind_kmph}km/h", font=font, fill="yellow")

    draw.text((4, 96), f"LL:{snapshot.weather_precip_mm}mm", font=font, fill="green")
    draw.text((68, 96), f"P:{snapshot.weather_pressure_mb}mb", font=font, fill="green")

    draw_footer(draw, font, snapshot)
    return image
