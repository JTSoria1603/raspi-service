from app.rendering import (
    LOGO,
    draw_header,
    draw_home_footer,
    draw_temperature,
    new_canvas,
    paste_weather_icon,
)


def render(snapshot):
    image, draw, font = new_canvas()

    draw_header(draw, font, "Bienvenido", "Tomy")

    draw.text((4, 40), "IP:", font=font, fill="green")
    draw.text((28, 40), snapshot.local_ip, font=font, fill="white")

    draw_temperature(draw, 4, 58, f"CPU:{snapshot.cpu_temp}", font, "yellow")
    draw.text((4, 74), f"RAM:{snapshot.ram_percent:.0f}%", font=font, fill="yellow")

    draw_temperature(draw, 4, 94, f"Clima:{snapshot.weather_temp}", font, "cyan")
    paste_weather_icon(image, draw, snapshot, x=73, y=91, size=(26, 24))

    image.paste(LOGO, (86, 45), LOGO)
    draw_home_footer(draw, font, snapshot)

    return image
