import os
import math
from PIL import Image, ImageDraw, ImageFont

def generate_creative():
    width, height = 1080, 1350
    img = Image.new("RGB", (width, height), (11, 15, 25))
    draw = ImageDraw.Draw(img)

    # 1. Background Gradient (deep midnight blue to rich indigo)
    for y in range(height):
        ratio = y / height
        r = int(10 + 12 * math.sin(ratio * math.pi))
        g = int(14 + 10 * math.sin(ratio * math.pi))
        b = int(24 + 35 * math.sin(ratio * math.pi))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 2. Ambient lighting overlay
    glow = Image.new("RGB", (width, height), (0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    cx, cy = width // 2, 520
    for radius in range(480, 0, -20):
        intensity = int(35 * (1 - radius / 480))
        glow_draw.ellipse(
            [cx - radius, cy - radius, cx + radius, cy + radius],
            fill=(intensity, int(intensity * 1.1), int(intensity * 1.8)),
        )

    img = Image.blend(img, glow, 0.6)
    draw = ImageDraw.Draw(img)

    # 3. Outer border and geometric film accents
    draw.rectangle([40, 40, width - 40, height - 40], outline=(45, 55, 78), width=2)
    draw.rectangle([48, 48, width - 48, height - 48], outline=(30, 40, 60), width=1)

    # Corner brackets
    corner_len = 36
    for (x, y, dx, dy) in [
        (40, 40, 1, 1),
        (width - 40, 40, -1, 1),
        (40, height - 40, 1, -1),
        (width - 40, height - 40, -1, -1),
    ]:
        draw.line([(x, y), (x + dx * corner_len, y)], fill=(99, 102, 241), width=4)
        draw.line([(x, y), (x, y + dy * corner_len)], fill=(99, 102, 241), width=4)

    # 4. Fonts
    font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 68)
    font_subtitle = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 28)
    font_brand = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 32)
    font_badge = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 26)
    font_meta_lbl = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)
    font_meta_val = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 30)
    font_url = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 30)
    font_tagline = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 32)
    font_small = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 20)

    # 5. Header Brand
    draw.rounded_rectangle(
        [width // 2 - 200, 90, width // 2 + 200, 145],
        radius=28,
        fill=(23, 30, 48),
        outline=(60, 75, 105),
        width=1,
    )
    draw.text(
        (width // 2, 117),
        "OTTTRACKER.IN",
        fill=(224, 231, 255),
        font=font_brand,
        anchor="mm",
    )

    # 6. Streaming Announcement Label
    draw.text(
        (width // 2, 215),
        "STREAMING ALERT",
        fill=(129, 140, 248),
        font=font_badge,
        anchor="mm",
    )

    # Netflix Badge
    net_w, net_h = 320, 58
    net_x = (width - net_w) // 2
    draw.rounded_rectangle(
        [net_x, 260, net_x + net_w, 260 + net_h],
        radius=14,
        fill=(229, 9, 20),
    )
    draw.text(
        (width // 2, 289),
        "NOW ON NETFLIX",
        fill=(255, 255, 255),
        font=font_badge,
        anchor="mm",
    )

    # 7. Hero Movie Card
    card_top = 370
    card_h = 470
    card_left, card_right = 90, width - 90
    draw.rounded_rectangle(
        [card_left, card_top, card_right, card_top + card_h],
        radius=24,
        fill=(18, 24, 40),
        outline=(51, 65, 85),
        width=2,
    )

    # Card subtle top accent line
    draw.line(
        [(card_left + 40, card_top), (card_right - 40, card_top)],
        fill=(99, 102, 241),
        width=3,
    )

    # Movie Title
    draw.text(
        (width // 2, card_top + 100),
        "ROMANCHAKAM",
        fill=(255, 255, 255),
        font=font_title,
        anchor="mm",
    )

    # Tagline
    draw.text(
        (width // 2, card_top + 180),
        "Prema, Haasyam, Uthkanta",
        fill=(148, 163, 184),
        font=font_tagline,
        anchor="mm",
    )

    # Horizontal separator in card
    draw.line(
        [(card_left + 60, card_top + 240), (card_right - 60, card_top + 240)],
        fill=(38, 48, 70),
        width=1,
    )

    # Card Metadata row (3 items)
    meta_y = card_top + 330
    col_w = (card_right - card_left) // 3
    col1_x = card_left + col_w // 2
    col2_x = card_left + col_w + col_w // 2
    col3_x = card_left + 2 * col_w + col_w // 2

    # Runtime
    draw.text((col1_x, meta_y - 20), "RUNTIME", fill=(100, 116, 139), font=font_meta_lbl, anchor="mm")
    draw.text((col1_x, meta_y + 22), "140 Mins", fill=(241, 245, 249), font=font_meta_val, anchor="mm")

    # Genres
    draw.text((col2_x, meta_y - 20), "GENRE", fill=(100, 116, 139), font=font_meta_lbl, anchor="mm")
    draw.text((col2_x, meta_y + 22), "Comedy, Romance", fill=(241, 245, 249), font=font_meta_val, anchor="mm")

    # Release Date
    draw.text((col3_x, meta_y - 20), "RELEASED", fill=(100, 116, 139), font=font_meta_lbl, anchor="mm")
    draw.text((col3_x, meta_y + 22), "Oct 01, 2026", fill=(241, 245, 249), font=font_meta_val, anchor="mm")

    # Vertical dividers between columns
    draw.line([(card_left + col_w, meta_y - 30), (card_left + col_w, meta_y + 40)], fill=(38, 48, 70), width=1)
    draw.line([(card_left + 2 * col_w, meta_y - 30), (card_left + 2 * col_w, meta_y + 40)], fill=(38, 48, 70), width=1)

    # 8. Bottom Information Box
    box_top = 890
    box_h = 240
    draw.rounded_rectangle(
        [card_left, box_top, card_right, box_top + box_h],
        radius=20,
        fill=(15, 20, 34),
        outline=(40, 52, 75),
        width=1,
    )

    draw.text(
        (width // 2, box_top + 50),
        "FULL DETAILS & RATINGS AT",
        fill=(148, 163, 184),
        font=font_subtitle,
        anchor="mm",
    )
    url_w, url_h = 580, 64
    url_x = (width - url_w) // 2
    draw.rounded_rectangle(
        [url_x, box_top + 90, url_x + url_w, box_top + 90 + url_h],
        radius=14,
        fill=(30, 41, 59),
        outline=(99, 102, 241),
        width=2,
    )
    draw.text(
        (width // 2, box_top + 90 + url_h // 2),
        "otttracker.in/movies/6316",
        fill=(248, 250, 252),
        font=font_url,
        anchor="mm",
    )

    draw.text(
        (width // 2, box_top + 195),
        "Track all OTT releases across Netflix, Prime Video, Hotstar & more",
        fill=(100, 116, 139),
        font=font_small,
        anchor="mm",
    )

    # 9. Footer
    draw.text(
        (width // 2, height - 90),
        "Official OTTTracker Release Announcement",
        fill=(71, 85, 105),
        font=font_subtitle,
        anchor="mm",
    )

    os.makedirs("media/instagram", exist_ok=True)
    out_path = "media/instagram/6316_romanchakam_instagram.jpg"
    img.save(out_path, "JPEG", quality=95, optimize=True)
    print(f"Generated original creative: {out_path} ({os.path.getsize(out_path)} bytes)")

if __name__ == "__main__":
    generate_creative()
