from app.rendering import (
    LOGO,
    draw_header,
    draw_home_footer,
    draw_temperature,
    new_canvas,
    paste_weather_icon,
    theme_color,
)


def render(snapshot, theme="dark"):
    image, draw, font = new_canvas(theme)

    draw_header(draw, font, "Bienvenido", "Tomy", theme)

    draw.text((4, 40), "IP:", font=font, fill=theme_color(theme, "green"))
    draw.text((28, 40), snapshot.local_ip, font=font, fill=theme_color(theme, "text"))

    draw_temperature(draw, 4, 58, f"CPU:{snapshot.cpu_temp}", font, theme_color(theme, "yellow"))
    draw.text((4, 74), f"RAM:{snapshot.ram_percent:.0f}%", font=font, fill=theme_color(theme, "yellow"))

    draw_temperature(draw, 4, 94, f"Clima:{snapshot.weather_temp}", font, theme_color(theme, "cyan"))
    paste_weather_icon(image, draw, snapshot, x=73, y=91, size=(26, 24), theme=theme)

    image.paste(LOGO, (86, 45), LOGO)
    draw_home_footer(draw, font, snapshot, theme)

    return image
