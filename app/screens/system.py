from app.rendering import draw_footer, draw_header, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_header(draw, font, "System", "Raspberry")
    draw.text((4, 43), "CPU temp", font=font, fill="yellow")
    draw.text((78, 43), snapshot.cpu_temp, font=font, fill="white")

    draw.text((4, 63), "RAM", font=font, fill="yellow")
    draw.rectangle((32, 65, 118, 73), outline="white")
    fill_width = int(84 * min(max(snapshot.ram_percent, 0), 100) / 100)
    draw.rectangle((34, 67, 34 + fill_width, 71), fill="cyan")
    draw.text((78, 80), f"{snapshot.ram_percent:.0f}%", font=font, fill="white")

    draw_footer(draw, font, snapshot)
    return image
