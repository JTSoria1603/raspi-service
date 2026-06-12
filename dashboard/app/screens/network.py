from app.rendering import draw_compact_header, draw_footer, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_compact_header(draw, font, "Network")
    draw.text((4, 31), "Local:", font=font, fill="green")
    draw.text((4, 44), snapshot.local_ip, font=font, fill="white")

    draw.text((4, 63), "Tailscale:", font=font, fill="cyan")
    draw.text((4, 76), snapshot.tailscale_ip, font=font, fill="white")

    status = "online" if snapshot.tailscale_online else "offline"
    color = "green" if snapshot.tailscale_online else "red"
    draw.text((72, 31), status, font=font, fill=color)

    draw_footer(draw, font, snapshot)
    return image
