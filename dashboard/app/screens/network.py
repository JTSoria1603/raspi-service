from app.rendering import draw_compact_header, draw_footer, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_compact_header(draw, font, "Network")

    draw.text((4, 28), "IP:", font=font, fill="green")
    draw.text((28, 28), snapshot.local_ip, font=font, fill="white")

    draw.text((4, 44), "IF:", font=font, fill="yellow")
    draw.text((28, 44), snapshot.network_interface, font=font, fill="white")

    status = "online" if snapshot.tailscale_online else "offline"
    color = "green" if snapshot.tailscale_online else "red"
    draw.text((74, 44), status, font=font, fill=color)

    draw.text((4, 62), "TS:", font=font, fill="cyan")
    draw.text((28, 62), snapshot.tailscale_ip, font=font, fill="white")

    draw.text((4, 82), f"RX:{snapshot.network_rx}", font=font, fill="white")
    draw.text((68, 82), f"TX:{snapshot.network_tx}", font=font, fill="white")

    draw.text((4, 98), f"UP:{snapshot.network_up_interfaces}", font=font, fill="green")

    draw_footer(draw, font, snapshot)
    return image
