from app.rendering import draw_footer, draw_header, new_canvas


def render(snapshot):
    image, draw, font = new_canvas()

    draw_header(draw, font, "Network", "IPs")
    draw.text((4, 42), "Local:", font=font, fill="green")
    draw.text((4, 55), snapshot.local_ip, font=font, fill="white")

    draw.text((4, 74), "Tailscale:", font=font, fill="cyan")
    draw.text((4, 87), snapshot.tailscale_ip, font=font, fill="white")

    status = "online" if snapshot.tailscale_online else "offline"
    color = "green" if snapshot.tailscale_online else "red"
    draw.text((72, 42), status, font=font, fill=color)

    draw_footer(draw, font, snapshot)
    return image
