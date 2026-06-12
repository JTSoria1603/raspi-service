from app.rendering import draw_compact_header, draw_footer, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_compact_header(draw, font, "Network")

    status_color = "green" if snapshot.tailscale_online else "red"

    draw.text((4, 29), "IP", font=font, fill="green")
    draw.text((26, 29), snapshot.local_ip, font=font, fill="white")

    draw.text((4, 47), "TS", font=font, fill="cyan")
    draw.text((26, 47), snapshot.tailscale_ip, font=font, fill="white")
    draw.ellipse((116, 47, 124, 55), fill=status_color)

    draw.line((4, 65, 124, 65), fill="blue")

    draw.text((4, 72), "IF", font=font, fill="yellow")
    draw.text((26, 72), snapshot.network_interface, font=font, fill="white")
    draw.text((70, 72), f"UP:{snapshot.network_up_interfaces}", font=font, fill="green")

    draw.text((4, 90), f"RX {snapshot.network_rx}", font=font, fill="white")
    draw.text((68, 90), f"TX {snapshot.network_tx}", font=font, fill="white")

    draw_footer(draw, font, snapshot)
    return image
