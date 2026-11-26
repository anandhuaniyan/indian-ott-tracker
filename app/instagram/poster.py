"""Official Poster Compositor for Instagram (1080 x 1350, 4:5 Portrait)."""

from __future__ import annotations

import io
import logging
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import httpx
from PIL import Image, ImageDraw, ImageFont

from app.instagram.config import MEDIA_INSTAGRAM_DIR, MAIN_REPO_DIR
from app.mock_pinterest.official_poster import download_official_poster

logger = logging.getLogger(__name__)

LANGUAGE_DISPLAY_NAMES = {
    "hi": "Hindi",
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "mr": "Marathi",
    "bn": "Bengali",
    "pa": "Punjabi",
    "gu": "Gujarati",
    "or": "Odia",
    "as": "Assamese",
    "en": "English",
    "fr": "French",
    "es": "Spanish",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
}


def sanitize_filename(title: str) -> str:
    """Create a clean filesystem-safe slug."""
    clean = re.sub(r"[^\w\s-]", "", title or "movie")
    return re.sub(r"[-\s]+", "_", clean).strip("_").lower()[:40]


def render_pratap_instagram_poster(
    source_img: Image.Image,
    output_path: Path,
    language: str,
    year: int | str,
    genres: list[str] | str,
    platform: str | None = None,
    target_w: int = 1080,
    target_h: int = 1350,
) -> Path:
    """Render the exact Pratap template locked at 1080 x 1350 (4:5 portrait) with pure Pillow."""
    img = source_img.copy().convert("RGBA")
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    # 1. Full-bleed aspect-preserving crop & resize (LANCZOS)
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # 2. Bottom gradient vignette (36% height)
    vignette = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    v_height = int(target_h * 0.36)
    v_start_y = target_h - v_height
    for y in range(v_height):
        alpha = int(225 * (y / v_height) ** 1.3)
        v_draw.line([(0, v_start_y + y), (target_w, v_start_y + y)], fill=(10, 12, 16, alpha))

    img = Image.alpha_composite(img, vignette)
    draw = ImageDraw.Draw(img)

    # 3. Typography
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    if os.path.exists(win_reg) and os.path.exists(win_bold):
        font_badge = ImageFont.truetype(win_reg, 26)
        font_footer = ImageFont.truetype(win_bold, 24)
    else:
        font_badge = ImageFont.load_default()
        font_footer = ImageFont.load_default()

    # 4. Brand Footer Bar (54px)
    footer_h = 54
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text(
        (target_w // 2, target_h - footer_h // 2),
        "OTT Tracker • otttracker.in",
        fill=(240, 245, 255),
        font=font_footer,
        anchor="mm",
    )

    # 5. Metadata Badges
    genres_str = ", ".join(genres[:2]) if isinstance(genres, list) else str(genres)
    b1_text = f"[ {language} • {year} • {genres_str} ]"

    b1_bbox = draw.textbbox((0, 0), b1_text, font=font_badge)
    b1_w = b1_bbox[2] - b1_bbox[0] + 48
    b1_h = b1_bbox[3] - b1_bbox[1] + 22

    has_platform = bool(platform and str(platform).strip() and str(platform).strip().lower() not in ("none", "unknown", ""))
    if has_platform:
        b2_text = f"[ Streaming on {str(platform).strip()} ]"
        b2_bbox = draw.textbbox((0, 0), b2_text, font=font_badge)
        b2_w = b2_bbox[2] - b2_bbox[0] + 48
        b2_h = b2_bbox[3] - b2_bbox[1] + 22

        badge_spacing = 16
        b1_y = target_h - footer_h - 26 - b2_h - badge_spacing - b1_h
        b2_y = target_h - footer_h - 26 - b2_h
    else:
        b1_y = target_h - footer_h - 26 - b1_h

    # Badge 1: [ Language • Year • Genres ]
    b1_x0 = (target_w - b1_w) // 2
    draw.rounded_rectangle(
        [(b1_x0, b1_y), (b1_x0 + b1_w, b1_y + b1_h)],
        radius=14,
        fill=(15, 20, 28, 215),
        outline=(210, 185, 140, 200),
        width=2,
    )
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    # Badge 2: [ Streaming on Platform ] (only when available)
    if has_platform:
        b2_x0 = (target_w - b2_w) // 2
        draw.rounded_rectangle(
            [(b2_x0, b2_y), (b2_x0 + b2_w, b2_y + b2_h)],
            radius=14,
            fill=(15, 20, 28, 215),
            outline=(210, 185, 140, 200),
            width=2,
        )
        draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    out_rgb = img.convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_rgb.save(output_path, format="JPEG", quality=95, optimize=True)
    return output_path


def copy_poster_to_container(local_file: Path) -> bool:
    """Copy rendered poster into indian_ott_api container's /app/media/instagram/ volume."""
    try:
        dest = f"indian_ott_api:/app/media/instagram/{local_file.name}"
        res = subprocess.run(["docker", "cp", str(local_file), dest], capture_output=True, text=True, check=True)
        return True
    except Exception as exc:
        logger.error("Failed to docker cp %s into container: %s", local_file, exc)
        return False


def build_instagram_caption(
    movie_id: int,
    title: str,
    year: int | str,
    language: str,
    genres: list[str],
    platform: str | None = None,
    theatrical_date: str | None = None,
) -> str:
    """Format engaging and clean Instagram caption."""
    has_platform = bool(platform and str(platform).strip() and str(platform).strip().lower() not in ("none", "unknown", ""))
    clean_title = re.sub(r"[^\w]", "", title)
    clean_lang = re.sub(r"[^\w]", "", language)

    genres_str = ", ".join(genres[:3]) if genres else "Feature Film"

    if has_platform:
        ott_status_line = f"📺 OTT Status: Now Streaming on {platform}"
    else:
        ott_status_line = "⚡ OTT Status: Coming Soon to Streaming"

    lines = [
        f"🎬 {title} ({year})",
        "",
        f"🗣️ Language: {language}",
        f"🎭 Genres: {genres_str}",
    ]
    if theatrical_date:
        lines.append(f"📅 Release Date: {theatrical_date}")

    lines.extend([
        ott_status_line,
        "",
        "Track official digital release dates & verified streaming updates:",
        f"👉 https://otttracker.in/movies/{movie_id}",
        "",
    ])

    hashtags = ["#OTTTracker", f"#{clean_title}", f"#{clean_lang}Cinema", "#IndianCinema"]
    if has_platform:
        hashtags.append(f"#{re.sub(r'[^\\w]', '', platform)}")
        hashtags.append("#NowStreaming")
    else:
        hashtags.append("#ComingSoon")
        hashtags.append("#OTTRelease")
    for g in genres[:2]:
        hashtags.append(f"#{re.sub(r'[^\\w]', '', g)}")

    lines.append(" ".join(hashtags))
    return "\n".join(lines)
