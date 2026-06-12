from app.rendering import draw_compact_header, draw_footer, new_canvas, theme_color


def render(snapshot, theme="dark"):
    image, draw, font = new_canvas(theme)

    draw_compact_header(draw, font, "Network", theme)

    status_color = theme_color(theme, "green" if snapshot.tailscale_online else "red")

    draw.text((4, 29), "IP", font=font, fill=theme_color(theme, "green"))
    draw.text((26, 29), snapshot.local_ip, font=font, fill=theme_color(theme, "text"))

    draw.text((4, 47), "TS", font=font, fill=theme_color(theme, "cyan"))
    draw.text((26, 47), snapshot.tailscale_ip, font=font, fill=theme_color(theme, "text"))
    draw.ellipse((116, 47, 124, 55), fill=status_color)

    draw.line((4, 65, 124, 65), fill=theme_color(theme, "blue"))

    draw.text((4, 72), "IF", font=font, fill=theme_color(theme, "yellow"))
    draw.text((26, 72), snapshot.network_interface, font=font, fill=theme_color(theme, "text"))
    draw.text((70, 72), f"UP:{snapshot.network_up_interfaces}", font=font, fill=theme_color(theme, "green"))

    draw.text((4, 90), f"RX {snapshot.network_rx}", font=font, fill=theme_color(theme, "text"))
    draw.text((68, 90), f"TX {snapshot.network_tx}", font=font, fill=theme_color(theme, "text"))

    draw_footer(draw, font, snapshot, theme)
    return image
