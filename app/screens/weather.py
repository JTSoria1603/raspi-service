from app.rendering import draw_footer, draw_header, draw_weather_icon, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_header(draw, font, "Clima", "Concepcion")
    draw.text((4, 45), f"{snapshot.weather_temp}C", font=font, fill="cyan")
    draw.text((4, 62), snapshot.weather_desc[:20], font=font, fill="white")
    draw_weather_icon(draw, snapshot.weather_desc, x=86, y=45)

    draw_footer(draw, font, snapshot)
    return image
