"""
Future Films Advanced Template Engine for OTT Tracker
Renders world-class cinematic social cards for upcoming, announced, and theatrical releases.
Supported Formats:
  - Instagram Portrait: 1080 x 1350 (4:5)
  - Pinterest Tall: 1000 x 1500 (2:3)
"""

import os
import sys
import math
from datetime import date, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

FONT_BAHNSCHRIFT = r"C:\Windows\Fonts\bahnschrift.ttf"
FONT_SEGOE_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEGOE_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SEGOE_SEMILIGHT = r"C:\Windows\Fonts\segoeuisl.ttf"

LANG_MAP = {
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
    "gu": "Gujarati",
    "en": "English",
    "ko": "Korean",
    "ja": "Japanese",
    "zh": "Chinese",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "it": "Italian",
}

def get_font(path: str, size: int):
    if os.path.exists(path):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf" if "b" in path.lower() else "DejaVuSans.ttf", size)
    except Exception:
        return ImageFont.load_default()

def format_countdown_text(theatrical_date, release_status="UPCOMING", today_dt=None):
    if today_dt is None:
        today_dt = date(2026, 10, 20)
    elif isinstance(today_dt, datetime):
        today_dt = today_dt.date()

    if isinstance(theatrical_date, str):
        try:
            theatrical_date = datetime.strptime(theatrical_date[:10], "%Y-%m-%d").date()
        except Exception:
            theatrical_date = None

    if theatrical_date:
        days_left = (theatrical_date - today_dt).days
        formatted_date = theatrical_date.strftime("%b %d, %Y").upper()

        if days_left == 0:
            return "🔥 IN THEATRES TODAY", "TODAY"
        elif days_left == 1:
            return "⏳ IN THEATRES TOMORROW", "1 DAY TO GO"
        elif 1 < days_left <= 60:
            return f"IN THEATRES • {formatted_date}", f"{days_left} DAYS TO GO"
        elif days_left > 60:
            return f"IN THEATRES • {formatted_date}", "COMING SOON"
        else:
            return "NOW PLAYING IN THEATRES", "IN CINEMAS"
    
    if release_status == "ANNOUNCED":
        return "OFFICIAL ANNOUNCEMENT", "IN PRODUCTION"
    elif release_status == "DIRECT_TO_OTT":
        return "DIGITAL OTT PREMIERE", "COMING SOON"
    
    return "UPCOMING THEATRICAL RELEASE", "COMING SOON"

def extract_dominant_color(im: Image.Image):
    """Samples poster to find an atmospheric accent color."""
    small = im.resize((64, 64), Image.Resampling.BOX).convert("RGB")
    colors = small.getcolors(maxcolors=4096)
    if not colors:
        return (229, 9, 20)  # Brand red default
    
    # Sort by vividness (saturation * brightness)
    best_color = (229, 9, 20)
    best_score = -1
    for count, (r, g, b) in colors:
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        if max_c < 50 or max_c > 245 or (max_c - min_c) < 30:
            continue
        sat = (max_c - min_c) / max_c
        score = count * sat * (max_c / 255.0)
        if score > best_score:
            best_score = score
            best_color = (r, g, b)
            
    return best_color

def draw_glass_card(draw: ImageDraw.ImageDraw, box: tuple, radius: int = 20, fill=(15, 23, 42, 220), border_fill=(255, 255, 255, 45)):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=border_fill, width=1)
    # Specular top highlight line
    draw.line([(x1 + radius, y1), (x2 - radius, y1)], fill=(255, 255, 255, 75), width=1)

def render_advanced_future_template(
    poster_source: Image.Image,
    movie_data: dict,
    target_w: int = 1080,
    target_h: int = 1350,
    style: str = "hero_stage"
) -> Image.Image:
    """
    Renders an advanced future film template.
    target_w x target_h:
      (1080, 1350) for Instagram Portrait
      (1000, 1500) for Pinterest Tall
    styles:
      - 'hero_stage': 3D Floating poster with dynamic ambient glow and glass console.
      - 'imax_fullbleed': Cinematic edge-to-edge poster with seamless fade to command deck.
    """
    if style == "imax_fullbleed":
        return render_advanced_imax_future_template(poster_source, movie_data, target_w, target_h)
    return render_advanced_hero_stage_template(poster_source, movie_data, target_w, target_h)

def render_advanced_hero_stage_template(
    poster_source: Image.Image,
    movie_data: dict,
    target_w: int = 1080,
    target_h: int = 1350
) -> Image.Image:
    is_tall = (target_h / target_w) > 1.35  # Pinterest ratio
    canvas = Image.new("RGBA", (target_w, target_h), (8, 11, 18, 255))
    accent_rgb = extract_dominant_color(poster_source)

    # -------------------------------------------------------------
    # 1. ATMOSPHERIC AMBIENT BACKGROUND
    # -------------------------------------------------------------
    # Stretch & heavily blur poster for vibrant ambient backdrop
    bg_w = int(target_w * 1.2)
    bg_h = int(target_h * 1.2)
    bg_poster = poster_source.copy().convert("RGB")
    bg_poster = bg_poster.resize((bg_w, bg_h), Image.Resampling.BILINEAR)
    bg_poster = bg_poster.filter(ImageFilter.GaussianBlur(radius=55))
    
    # Darken and enhance contrast
    bg_poster = ImageEnhance.Brightness(bg_poster).enhance(0.40)
    bg_poster = ImageEnhance.Color(bg_poster).enhance(1.25)
    
    # Crop to canvas
    crop_x = (bg_w - target_w) // 2
    crop_y = (bg_h - target_h) // 2
    bg_canvas = bg_poster.crop((crop_x, crop_y, crop_x + target_w, crop_y + target_h)).convert("RGBA")
    
    # Vignette & Gradient Overlays
    vignette = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    
    # Spotlight radial glow behind where the poster will sit
    spot_center_x = target_w // 2
    spot_center_y = int(target_h * 0.35) if is_tall else int(target_h * 0.34)
    glow_radius = int(target_w * 0.55)
    for r in range(glow_radius, 0, -8):
        prog = r / glow_radius
        alpha = int(45 * (1 - prog) ** 1.5)
        v_draw.ellipse(
            [(spot_center_x - r, spot_center_y - r), (spot_center_x + r, spot_center_y + r)],
            fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], alpha)
        )

    # Top dark vignette
    for y in range(int(target_h * 0.20)):
        alpha = int(200 * (1 - y / (target_h * 0.20)))
        v_draw.line([(0, y), (target_w, y)], fill=(6, 9, 15, alpha))

    # Bottom dark vignette (heavy to ensure metadata readability)
    grad_start = int(target_h * 0.50)
    for y in range(grad_start, target_h):
        prog = (y - grad_start) / (target_h - grad_start)
        alpha = int(255 * (prog ** 1.1))
        v_draw.line([(0, y), (target_w, y)], fill=(6, 9, 15, alpha))

    canvas = Image.alpha_composite(canvas, bg_canvas)
    canvas = Image.alpha_composite(canvas, vignette)
    draw = ImageDraw.Draw(canvas)

    # -------------------------------------------------------------
    # 2. FLOATING HERO POSTER (3D DEPTH STAGING)
    # -------------------------------------------------------------
    # Compute poster dimensions preserving 2:3 aspect ratio
    poster_w = int(target_w * 0.58) if is_tall else int(target_w * 0.54)
    poster_h = int(poster_w * 1.50)
    
    poster_top = int(target_h * 0.12) if is_tall else int(target_h * 0.11)
    poster_left = (target_w - poster_w) // 2
    poster_box = (poster_left, poster_top, poster_left + poster_w, poster_top + poster_h)

    # Drop Shadow Generation (multi-layered blur)
    shadow_pad = 40
    shadow_img = Image.new("RGBA", (poster_w + shadow_pad * 2, poster_h + shadow_pad * 2), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_img)
    # Draw soft shadow rounded rect
    s_draw.rounded_rectangle(
        [(shadow_pad, shadow_pad + 10), (shadow_pad + poster_w, shadow_pad + poster_h + 10)],
        radius=22,
        fill=(0, 0, 0, 185)
    )
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(radius=20))
    canvas.paste(shadow_img, (poster_left - shadow_pad, poster_top - shadow_pad), shadow_img)

    # Prepare rounded poster with crisp borders
    post_scaled = poster_source.copy().convert("RGBA").resize((poster_w, poster_h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (poster_w, poster_h), 0)
    m_draw = ImageDraw.Draw(mask)
    m_draw.rounded_rectangle([(0, 0), (poster_w, poster_h)], radius=20, fill=255)
    
    post_rounded = Image.new("RGBA", (poster_w, poster_h), (0, 0, 0, 0))
    post_rounded.paste(post_scaled, (0, 0), mask=mask)
    
    # 1.5px subtle glass border
    post_border_draw = ImageDraw.Draw(post_rounded)
    post_border_draw.rounded_rectangle(
        [(0, 0), (poster_w - 1, poster_h - 1)],
        radius=20,
        outline=(255, 255, 255, 60),
        width=2
    )
    canvas.paste(post_rounded, (poster_left, poster_top), post_rounded)

    # -------------------------------------------------------------
    # 3. TOP FUTURISTIC HUD BAR
    # -------------------------------------------------------------
    top_y = int(target_h * 0.038)
    margin_x = int(target_w * 0.05)

    font_hud = get_font(FONT_BAHNSCHRIFT, 21 if is_tall else 22)
    font_hud_sm = get_font(FONT_SEGOE_BOLD, 18)

    # Left Pill: Glowing Intel Badge
    left_badge_text = "FUTURE CINEMA INTEL"
    lb_bbox = draw.textbbox((0, 0), left_badge_text, font=font_hud)
    lb_text_w = lb_bbox[2] - lb_bbox[0]
    lb_w = lb_text_w + 58
    lb_h = (lb_bbox[3] - lb_bbox[1]) + 20
    
    draw_glass_card(draw, (margin_x, top_y, margin_x + lb_w, top_y + lb_h), radius=lb_h//2, fill=(10, 15, 25, 230), border_fill=(255, 255, 255, 55))
    
    # Draw real glowing anti-aliased dot
    dot_cx = margin_x + 22
    dot_cy = top_y + lb_h // 2
    # Outer glow
    draw.ellipse([(dot_cx - 6, dot_cy - 6), (dot_cx + 6, dot_cy + 6)], fill=(245, 158, 11, 70))
    # Inner solid dot
    draw.ellipse([(dot_cx - 4, dot_cy - 4), (dot_cx + 4, dot_cy + 4)], fill=(245, 158, 11, 255))
    
    draw.text((margin_x + 38, top_y + 10), left_badge_text, font=font_hud, fill=(241, 245, 249, 255))

    # Right Pill: Brand Intel Badge
    rb_text = "OTTTRACKER.IN"
    rb_bbox = draw.textbbox((0, 0), rb_text, font=font_hud)
    rb_text_w = rb_bbox[2] - rb_bbox[0]
    rb_w = rb_text_w + 36
    rb_h = (rb_bbox[3] - rb_bbox[1]) + 20
    rb_x = target_w - margin_x - rb_w

    draw_glass_card(draw, (rb_x, top_y, rb_x + rb_w, top_y + rb_h), radius=rb_h//2, fill=(10, 15, 25, 230), border_fill=(255, 255, 255, 55))
    draw.text((rb_x + 18, top_y + 10), rb_text, font=font_hud, fill=(229, 9, 20, 255))

    # -------------------------------------------------------------
    # 4. LOWER CINEMATIC GLASS CONSOLE
    # -------------------------------------------------------------
    card_margin_x = int(target_w * 0.045)
    card_w = target_w - 2 * card_margin_x
    card_top = poster_top + poster_h + (int(target_h * 0.024) if is_tall else int(target_h * 0.020))
    card_bottom = target_h - int(target_h * 0.034)
    card_h = card_bottom - card_top

    # Draw bottom glass console
    draw_glass_card(
        draw,
        (card_margin_x, card_top, card_margin_x + card_w, card_bottom),
        radius=24,
        fill=(11, 16, 26, 240),
        border_fill=(255, 255, 255, 42)
    )

    cur_y = card_top + (22 if is_tall else 18)
    card_center_x = target_w // 2

    # A. Countdown / Theatrical Arrival Ribbon
    theatrical_date = movie_data.get("theatrical_release_date")
    status_code = movie_data.get("release_status_code", "UPCOMING")
    ribbon_main, ribbon_badge = format_countdown_text(theatrical_date, status_code)

    font_ribbon = get_font(FONT_BAHNSCHRIFT, 22 if is_tall else 23)
    font_badge_sm = get_font(FONT_BAHNSCHRIFT, 18 if is_tall else 19)

    # Measure ribbon width
    rm_bbox = draw.textbbox((0, 0), ribbon_main, font=font_ribbon)
    rm_w = rm_bbox[2] - rm_bbox[0]
    
    rb_bbox = draw.textbbox((0, 0), ribbon_badge, font=font_badge_sm)
    rb_w = rb_bbox[2] - rb_bbox[0] + 24
    rb_h = rb_bbox[3] - rb_bbox[1] + 12

    total_ribbon_w = rm_w + rb_w + 16
    start_rx = card_center_x - total_ribbon_w // 2

    # Draw Ribbon Text (e.g. IN THEATRES • NOV 27, 2026)
    draw.text((start_rx, cur_y + 3), ribbon_main, font=font_ribbon, fill=(245, 158, 11, 255))
    
    # Draw Countdown Tag (e.g. [38 DAYS TO GO])
    tag_x = start_rx + rm_w + 16
    draw.rounded_rectangle(
        [(tag_x, cur_y), (tag_x + rb_w, cur_y + rb_h)],
        radius=rb_h // 2,
        fill=(229, 9, 20, 230),
        outline=(255, 255, 255, 60),
        width=1
    )
    draw.text((tag_x + 12, cur_y + 4), ribbon_badge, font=font_badge_sm, fill=(255, 255, 255, 255))

    cur_y += rb_h + (16 if is_tall else 12)

    # B. Movie Title (Bold, Multi-line support)
    title = movie_data.get("title", "Untitled").upper()
    font_title_size = 36 if len(title) > 28 else (42 if is_tall else 46)
    font_title = get_font(FONT_BAHNSCHRIFT, font_title_size)

    # Word wrap if too long
    words = title.split()
    lines = []
    curr_line = []
    for w in words:
        test_line = " ".join(curr_line + [w])
        tb = draw.textbbox((0, 0), test_line, font=font_title)
        if (tb[2] - tb[0]) <= (card_w - 60):
            curr_line.append(w)
        else:
            if curr_line:
                lines.append(" ".join(curr_line))
            curr_line = [w]
    if curr_line:
        lines.append(" ".join(curr_line))
    lines = lines[:2]  # Max 2 lines

    for l in lines:
        lb = draw.textbbox((0, 0), l, font=font_title)
        lw = lb[2] - lb[0]
        draw.text((card_center_x - lw // 2, cur_y), l, font=font_title, fill=(255, 255, 255, 255))
        cur_y += (lb[3] - lb[1]) + 8

    cur_y += (8 if is_tall else 4)

    # C. Metadata Chips Row: [ LANGUAGE ] [ GENRES ] [ PAN-INDIA / THEATRICAL ]
    raw_lang = movie_data.get("original_language", "")
    lang_display = LANG_MAP.get(raw_lang.lower(), raw_lang.upper()) if raw_lang else "CINEMA"
    genres = movie_data.get("genres") or "Action, Drama"
    if isinstance(genres, list):
        first_two_genres = ", ".join(str(g).strip() for g in genres[:2])
    else:
        first_two_genres = ", ".join([g.strip() for g in str(genres).split(",")[:2]])

    chips = [
        lang_display.upper(),
        first_two_genres.upper(),
        "WIDE THEATRICAL RELEASE" if is_tall else "THEATRICAL"
    ]

    font_chip = get_font(FONT_SEGOE_BOLD, 16 if is_tall else 17)
    chip_items = []
    for c in chips:
        cb = draw.textbbox((0, 0), c, font=font_chip)
        cw = cb[2] - cb[0] + 28
        ch = cb[3] - cb[1] + 14
        chip_items.append((c, cw, ch))

    total_chips_w = sum(c[1] for c in chip_items) + (len(chip_items) - 1) * 12
    chip_x = card_center_x - total_chips_w // 2

    for c_text, cw, ch in chip_items:
        draw.rounded_rectangle(
            [(chip_x, cur_y), (chip_x + cw, cur_y + ch)],
            radius=ch // 2,
            fill=(24, 34, 52, 220),
            outline=(255, 255, 255, 45),
            width=1
        )
        draw.text((chip_x + 14, cur_y + 6), c_text, font=font_chip, fill=(226, 232, 240, 240))
        chip_x += cw + 12

    cur_y += ch + 14

    # D. Extra Intel Line for Pinterest / Taller Ratio
    overview = movie_data.get("overview")
    tagline = movie_data.get("tagline")
    director = movie_data.get("director")
    cast = movie_data.get("cast")

    intel_line = None
    if director and cast:
        intel_line = f"Directed by {director}  •  Starring {cast}"
    elif director:
        intel_line = f"A Film by {director}"
    elif tagline:
        intel_line = f'"{tagline}"'
    elif overview and len(overview) > 10:
        # Short snippet
        snippet = overview[:95].strip()
        if len(overview) > 95:
            snippet += "..."
        intel_line = f'"{snippet}"'
    else:
        intel_line = "First Look & Theatrical Schedule Verified on OTT Tracker"

    if is_tall and intel_line:
        font_intel = get_font(FONT_SEGOE_SEMILIGHT, 18)
        ib_bbox = draw.textbbox((0, 0), intel_line, font=font_intel)
        ib_w = ib_bbox[2] - ib_bbox[0]
        draw.text((card_center_x - ib_w // 2, cur_y + 6), intel_line, font=font_intel, fill=(203, 213, 225, 210))

    # E. Verified Bottom Intelligence Stamp
    font_bot = get_font(FONT_SEGOE_REG, 16)
    font_bot_bold = get_font(FONT_SEGOE_BOLD, 16)

    bot_text_1 = "OFFICIAL FIRST LOOK & RELEASE INTEL"
    bot_text_2 = "otttracker.in"
    
    b1_bbox = draw.textbbox((0, 0), bot_text_1, font=font_bot)
    b1_w = b1_bbox[2] - b1_bbox[0]
    
    b2_bbox = draw.textbbox((0, 0), bot_text_2, font=font_bot_bold)
    b2_w = b2_bbox[2] - b2_bbox[0]
    
    bullet = "  •  "
    bullet_bbox = draw.textbbox((0, 0), bullet, font=font_bot)
    bullet_w = bullet_bbox[2] - bullet_bbox[0]
    
    full_bot_w = b1_w + bullet_w + b2_w
    bot_x = card_center_x - full_bot_w // 2
    bot_y = card_bottom - (30 if is_tall else 26)

    draw.text((bot_x, bot_y), bot_text_1, font=font_bot, fill=(148, 163, 184, 230))
    draw.text((bot_x + b1_w, bot_y), bullet, font=font_bot, fill=(100, 116, 139, 230))
    draw.text((bot_x + b1_w + bullet_w, bot_y), bot_text_2, font=font_bot_bold, fill=(245, 158, 11, 255))

    return canvas.convert("RGB")

def render_advanced_imax_future_template(
    poster_source: Image.Image,
    movie_data: dict,
    target_w: int = 1080,
    target_h: int = 1350
) -> Image.Image:
    """
    Renders the IMAX Full-Bleed Edition:
    Cinematic edge-to-edge poster with seamless fade to glassmorphic command deck.
    """
    is_tall = (target_h / target_w) > 1.35
    canvas = Image.new("RGBA", (target_w, target_h), (8, 11, 18, 255))
    accent_rgb = extract_dominant_color(poster_source)

    # 1. Edge-to-edge poster scaled to width
    post = poster_source.copy().convert("RGBA")
    pw, ph = post.size
    scale = target_w / float(pw)
    new_h = int(ph * scale)
    post_scaled = post.resize((target_w, new_h), Image.Resampling.LANCZOS)
    
    # Paste poster from top (crop bottom if needed)
    canvas.paste(post_scaled, (0, 0))

    # 2. Multi-stage cinematic gradient overlay
    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)

    # Top vignette for floating HUD
    for y in range(int(target_h * 0.18)):
        alpha = int(190 * (1 - y / (target_h * 0.18)))
        ov_draw.line([(0, y), (target_w, y)], fill=(6, 9, 15, alpha))

    # Bottom cinematic fade starting at 42% height
    fade_start = int(target_h * 0.42)
    for y in range(fade_start, target_h):
        prog = (y - fade_start) / (target_h - fade_start)
        alpha = int(255 * (prog ** 1.35))
        ov_draw.line([(0, y), (target_w, y)], fill=(8, 11, 18, alpha))

    canvas = Image.alpha_composite(canvas, overlay)
    draw = ImageDraw.Draw(canvas)

    # 3. Top HUD Bar
    top_y = int(target_h * 0.038)
    margin_x = int(target_w * 0.05)
    font_hud = get_font(FONT_BAHNSCHRIFT, 21 if is_tall else 22)

    # Left Pill
    lb_text = "THEATRICAL COUNTDOWN"
    lb_bbox = draw.textbbox((0, 0), lb_text, font=font_hud)
    lb_w = (lb_bbox[2] - lb_bbox[0]) + 58
    lb_h = (lb_bbox[3] - lb_bbox[1]) + 20
    draw_glass_card(draw, (margin_x, top_y, margin_x + lb_w, top_y + lb_h), radius=lb_h//2, fill=(10, 15, 25, 220), border_fill=(255, 255, 255, 50))
    
    dot_cx = margin_x + 22
    dot_cy = top_y + lb_h // 2
    draw.ellipse([(dot_cx - 6, dot_cy - 6), (dot_cx + 6, dot_cy + 6)], fill=(245, 158, 11, 70))
    draw.ellipse([(dot_cx - 4, dot_cy - 4), (dot_cx + 4, dot_cy + 4)], fill=(245, 158, 11, 255))
    draw.text((margin_x + 38, top_y + 10), lb_text, font=font_hud, fill=(241, 245, 249, 255))

    # Right Pill
    rb_text = "OTTTRACKER.IN"
    rb_bbox = draw.textbbox((0, 0), rb_text, font=font_hud)
    rb_w = (rb_bbox[2] - rb_bbox[0]) + 36
    rb_h = (rb_bbox[3] - rb_bbox[1]) + 20
    rb_x = target_w - margin_x - rb_w
    draw_glass_card(draw, (rb_x, top_y, rb_x + rb_w, top_y + rb_h), radius=rb_h//2, fill=(10, 15, 25, 220), border_fill=(255, 255, 255, 50))
    draw.text((rb_x + 18, top_y + 10), rb_text, font=font_hud, fill=(229, 9, 20, 255))

    # 4. Lower Info Marquee
    cur_y = int(target_h * 0.65) if is_tall else int(target_h * 0.61)
    center_x = target_w // 2

    theatrical_date = movie_data.get("theatrical_release_date")
    status_code = movie_data.get("release_status_code", "UPCOMING")
    ribbon_main, ribbon_badge = format_countdown_text(theatrical_date, status_code)

    font_ribbon = get_font(FONT_BAHNSCHRIFT, 22 if is_tall else 23)
    font_badge_sm = get_font(FONT_BAHNSCHRIFT, 18 if is_tall else 19)

    # Date Capsule Pill
    capsule_text = f"{ribbon_main}   |   {ribbon_badge}"
    cb = draw.textbbox((0, 0), capsule_text, font=font_ribbon)
    cw = (cb[2] - cb[0]) + 44
    ch = (cb[3] - cb[1]) + 20
    cap_x = center_x - cw // 2

    draw_glass_card(draw, (cap_x, cur_y, cap_x + cw, cur_y + ch), radius=ch//2, fill=(18, 26, 42, 235), border_fill=(245, 158, 11, 120))
    draw.text((cap_x + 22, cur_y + 10), ribbon_main, font=font_ribbon, fill=(245, 158, 11, 255))
    sep_off = draw.textbbox((0, 0), f"{ribbon_main}   |   ", font=font_ribbon)[2]
    draw.text((cap_x + 22 + sep_off, cur_y + 10), ribbon_badge, font=font_ribbon, fill=(255, 255, 255, 255))

    cur_y += ch + 20

    # Marquee Title
    title = movie_data.get("title", "Untitled").upper()
    font_title_size = 46 if len(title) > 28 else (54 if is_tall else 58)
    font_title = get_font(FONT_BAHNSCHRIFT, font_title_size)

    words = title.split()
    lines = []
    curr_line = []
    for w in words:
        test_line = " ".join(curr_line + [w])
        tb = draw.textbbox((0, 0), test_line, font=font_title)
        if (tb[2] - tb[0]) <= (target_w - 100):
            curr_line.append(w)
        else:
            if curr_line:
                lines.append(" ".join(curr_line))
            curr_line = [w]
    if curr_line:
        lines.append(" ".join(curr_line))
    lines = lines[:2]

    for l in lines:
        lb = draw.textbbox((0, 0), l, font=font_title)
        lw = lb[2] - lb[0]
        draw.text((center_x - lw // 2, cur_y), l, font=font_title, fill=(255, 255, 255, 255))
        cur_y += (lb[3] - lb[1]) + 10

    cur_y += 12

    # Chips Row
    raw_lang = movie_data.get("original_language", "")
    lang_display = LANG_MAP.get(raw_lang.lower(), raw_lang.upper()) if raw_lang else "CINEMA"
    genres = movie_data.get("genres") or "Action, Drama"
    if isinstance(genres, list):
        first_two_genres = ", ".join(str(g).strip() for g in genres[:2])
    else:
        first_two_genres = ", ".join([g.strip() for g in str(genres).split(",")[:2]])

    chips = [
        lang_display.upper(),
        first_two_genres.upper(),
        "WIDE THEATRICAL RELEASE" if is_tall else "THEATRICAL"
    ]

    font_chip = get_font(FONT_SEGOE_BOLD, 17 if is_tall else 18)
    chip_items = []
    for c in chips:
        cb = draw.textbbox((0, 0), c, font=font_chip)
        cw = cb[2] - cb[0] + 30
        ch = cb[3] - cb[1] + 16
        chip_items.append((c, cw, ch))

    total_chips_w = sum(c[1] for c in chip_items) + (len(chip_items) - 1) * 14
    chip_x = center_x - total_chips_w // 2

    for c_text, cw, ch in chip_items:
        draw.rounded_rectangle(
            [(chip_x, cur_y), (chip_x + cw, cur_y + ch)],
            radius=ch // 2,
            fill=(20, 28, 44, 230),
            outline=(255, 255, 255, 45),
            width=1
        )
        draw.text((chip_x + 15, cur_y + 8), c_text, font=font_chip, fill=(226, 232, 240, 240))
        chip_x += cw + 14

    cur_y += ch + 18

    # Extra Intel Line for Pinterest
    if is_tall:
        overview = movie_data.get("overview")
        intel_line = f'"{overview[:100]}..."' if overview and len(overview) > 10 else "Verified Theatrical Premiere • Real-time Countdown on OTT Tracker"
        font_intel = get_font(FONT_SEGOE_SEMILIGHT, 18)
        ib_bbox = draw.textbbox((0, 0), intel_line, font=font_intel)
        ib_w = ib_bbox[2] - ib_bbox[0]
        draw.text((center_x - ib_w // 2, cur_y + 4), intel_line, font=font_intel, fill=(180, 195, 215, 210))

    # Bottom Brand Footer
    font_bot = get_font(FONT_SEGOE_REG, 17)
    font_bot_bold = get_font(FONT_SEGOE_BOLD, 17)

    bot_text_1 = "OFFICIAL FIRST LOOK & RELEASE INTEL"
    bot_text_2 = "otttracker.in"
    b1_bbox = draw.textbbox((0, 0), bot_text_1, font=font_bot)
    b1_w = b1_bbox[2] - b1_bbox[0]
    b2_bbox = draw.textbbox((0, 0), bot_text_2, font=font_bot_bold)
    b2_w = b2_bbox[2] - b2_bbox[0]
    bullet = "  •  "
    bullet_bbox = draw.textbbox((0, 0), bullet, font=font_bot)
    bullet_w = bullet_bbox[2] - bullet_bbox[0]

    full_bot_w = b1_w + bullet_w + b2_w
    bot_x = center_x - full_bot_w // 2
    bot_y = target_h - int(target_h * 0.040)

    draw.text((bot_x, bot_y), bot_text_1, font=font_bot, fill=(148, 163, 184, 230))
    draw.text((bot_x + b1_w, bot_y), bullet, font=font_bot, fill=(100, 116, 139, 230))
    draw.text((bot_x + b1_w + bullet_w, bot_y), bot_text_2, font=font_bot_bold, fill=(245, 158, 11, 255))

    return canvas.convert("RGB")
