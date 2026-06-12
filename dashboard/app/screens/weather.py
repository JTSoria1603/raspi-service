from app.rendering import draw_compact_header, draw_footer, draw_weather_icon, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_compact_header(draw, font, "Clima")
    draw.text((4, 33), "Concepcion", font=font, fill="cyan")
    draw.text((4, 52), f"{snapshot.weather_temp}C", font=font, fill="cyan")
    draw.text((4, 70), snapshot.weather_desc[:20], font=font, fill="white")
    draw_weather_icon(draw, snapshot.weather_desc, x=86, y=45)

    draw_footer(draw, font, snapshot)
    return image
