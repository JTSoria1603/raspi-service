from app.rendering import draw_compact_header, draw_footer, draw_temperature, new_canvas, theme_color


def draw_bar(draw, x, y, width, percent, color, theme):
    percent = min(max(percent, 0), 100)
    draw.rectangle((x, y, x + width, y + 6), outline=theme_color(theme, "bar_outline"))
    fill_width = int((width - 2) * percent / 100)
    draw.rectangle((x + 1, y + 1, x + 1 + fill_width, y + 5), fill=color)


def render(snapshot, theme="dark"):
    image, draw, font = new_canvas(theme)

    draw_compact_header(draw, font, "System", theme)

    draw.text((4, 27), f"CPU {snapshot.cpu_percent:.0f}%", font=font, fill=theme_color(theme, "yellow"))
    draw_temperature(draw, 80, 27, snapshot.cpu_temp, font, theme_color(theme, "text"))
    draw_bar(draw, 4, 39, 116, snapshot.cpu_percent, theme_color(theme, "yellow"), theme)

    draw.text((4, 50), f"RAM {snapshot.ram_percent:.0f}%", font=font, fill=theme_color(theme, "cyan"))
    draw_bar(draw, 4, 62, 116, snapshot.ram_percent, theme_color(theme, "cyan"), theme)

    draw.text((4, 73), f"DSK {snapshot.disk_percent:.0f}%", font=font, fill=theme_color(theme, "green"))
    draw_bar(draw, 4, 85, 116, snapshot.disk_percent, theme_color(theme, "green"), theme)

    draw.text((4, 96), f"UP {snapshot.uptime}", font=font, fill=theme_color(theme, "text"))
    draw.text((68, 96), f"L {snapshot.load_avg}", font=font, fill=theme_color(theme, "text"))

    draw_footer(draw, font, snapshot, theme)
    return image
