"""Official Poster Template Compositor & Language Routing for OTTTracker Pinterest Pins.

Pure Pillow implementation (Zero AI / SDXL / diffusers).
Guarantees:
- Strictly 1000 x 1500 px canvas (2:3 aspect ratio).
- LANCZOS aspect-preserving full-bleed crop & resize.
- Bottom 36% height dark gradient vignette ((10, 12, 16, alpha) up to 225).
- Metadata pill badges: [ Language • Year • Genres ] and [ Status Text ].
- 54 px bottom brand footer bar: 'OTT Tracker • otttracker.in'.
- 12-board language folder & Pinterest board routing.
"""

from __future__ import annotations

import io
import logging
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

import httpx
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

# Primary file paths
GENERATED_ROOT = Path(r"C:\Users\anadh\Development\indian-ott-tracker\social_automation\generated")
TMDB_LOCAL_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker\media\posters\tmdb")
DEV_ROOT = Path(r"C:\Users\anadh\Development\indian-ott-tracker")


def get_generated_root() -> Path:
    """Return the output root directory, falling back cleanly to local path if permission denied."""
    override = os.environ.get("PINTEREST_OUTPUT_DIR")
    if override:
        p = Path(override)
        p.mkdir(parents=True, exist_ok=True)
        return p
    target = GENERATED_ROOT
    try:
        target.mkdir(parents=True, exist_ok=True)
        probe = target / ".probe_write"
        probe.touch()
        probe.unlink()
        return target
    except (PermissionError, OSError):
        local = (Path(__file__).resolve().parent.parent.parent / "social_automation" / "generated")
        local.mkdir(parents=True, exist_ok=True)
        return local


# 12-Board Language Routing Map
LANGUAGE_ROUTING: dict[str, dict[str, str]] = {
    "ml": {"subfolder": "ml", "board": "Malayalam Movies & OTT", "lang_name": "Malayalam"},
    "ta": {"subfolder": "ta", "board": "Tamil Movies & OTT", "lang_name": "Tamil"},
    "te": {"subfolder": "te", "board": "Telugu Movies & OTT", "lang_name": "Telugu"},
    "hi": {"subfolder": "hi", "board": "Hindi Movies & OTT", "lang_name": "Hindi"},
    "kn": {"subfolder": "kn", "board": "Kannada Movies & OTT", "lang_name": "Kannada"},
    "en": {"subfolder": "en", "board": "English & Hollywood Movies", "lang_name": "English"},
    "ko": {"subfolder": "ko", "board": "Korean Movies & OTT", "lang_name": "Korean"},
    "ja": {"subfolder": "ja", "board": "Japanese Movies & Anime", "lang_name": "Japanese"},
    "fr": {"subfolder": "fr", "board": "French Movies & OTT", "lang_name": "French"},
    "es": {"subfolder": "es", "board": "Spanish Movies & OTT", "lang_name": "Spanish"},
    "zh": {"subfolder": "zh", "board": "Chinese Movies & OTT", "lang_name": "Chinese"},
}
FALLBACK_ROUTING: dict[str, str] = {
    "subfolder": "intl",
    "board": "International Cinema & Anime",
    "lang_name": "International",
}


def get_routing(lang_code: str | None) -> dict[str, str]:
    """Retrieve language subfolder, target Pinterest board, and display name."""
    norm = (lang_code or "").strip().lower()
    return LANGUAGE_ROUTING.get(norm, FALLBACK_ROUTING)


def sanitize_filename(title: str) -> str:
    """Create a clean filesystem-safe title slug."""
    clean = re.sub(r"[^\w\s-]", "", title or "movie")
    return re.sub(r"[-\s]+", "_", clean).strip("_").lower()[:40]


def download_official_poster(
    poster_path: str | None,
    movie_id: int,
    client: httpx.Client | None = None,
) -> tuple[Image.Image | None, str]:
    """Fetch official poster from local cache, otttracker.in media, or TMDB CDN."""
    # 1. Check local TMDB directory on disk first (even if poster_path is None)
    worktree_dir = Path(__file__).resolve().parent.parent.parent
    for tmdb_dir in (worktree_dir / "media" / "posters" / "tmdb", TMDB_LOCAL_DIR):
        try:
            if tmdb_dir.exists():
                candidates = [
                    tmdb_dir / f"movie-{movie_id}.jpg",
                    tmdb_dir / f"{movie_id}.jpg",
                ]
                if poster_path:
                    clean_p = poster_path.lstrip("/")
                    candidates.insert(0, tmdb_dir / clean_p)
                    candidates.insert(0, tmdb_dir / Path(clean_p).name)
                for c in candidates:
                    try:
                        if c.exists() and c.stat().st_size > 1000:
                            return Image.open(c).convert("RGB"), f"LOCAL_CACHE: {c.name}"
                    except (PermissionError, OSError):
                        pass
        except (PermissionError, OSError):
            pass

    if not poster_path:
        return None, "NO_POSTER_PATH"

    clean_p = poster_path.lstrip("/")

    # Check local development media root
    if poster_path.startswith("/media/"):
        for root_p in (worktree_dir, DEV_ROOT):
            try:
                local_media_candidate = root_p / clean_p
                if local_media_candidate.exists() and local_media_candidate.stat().st_size > 1000:
                    return Image.open(local_media_candidate).convert("RGB"), f"LOCAL_MEDIA: {local_media_candidate.name}"
            except (PermissionError, OSError):
                pass

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Referer": "https://www.themoviedb.org/",
    }

    # 2. Check if absolute URL
    if poster_path.startswith("http://") or poster_path.startswith("https://"):
        try:
            if client:
                resp = client.get(poster_path, headers=headers)
                if resp.status_code == 200 and len(resp.content) > 1000:
                    return Image.open(io.BytesIO(resp.content)).convert("RGB"), "SITE_REMOTE_URL"
            else:
                with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as cli:
                    resp = cli.get(poster_path)
                    if resp.status_code == 200 and len(resp.content) > 1000:
                        return Image.open(io.BytesIO(resp.content)).convert("RGB"), "SITE_REMOTE_URL"
        except Exception as exc:
            logger.debug("Remote URL fetch failed: %s", exc)

    # 3. Check site media path if not found locally
    if poster_path.startswith("/media/"):
        site_url = f"https://otttracker.in{poster_path}"
        try:
            if client:
                resp = client.get(site_url, headers=headers)
                if resp.status_code == 200 and len(resp.content) > 1000:
                    return Image.open(io.BytesIO(resp.content)).convert("RGB"), f"OTTTRACKER_MEDIA: {poster_path}"
            else:
                with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as cli:
                    resp = cli.get(site_url)
                    if resp.status_code == 200 and len(resp.content) > 1000:
                        return Image.open(io.BytesIO(resp.content)).convert("RGB"), f"OTTTRACKER_MEDIA: {poster_path}"
        except Exception as exc:
            logger.debug("Site media path fetch failed: %s", exc)

    if movie_id:
        site_mid_url = f"https://otttracker.in/media/posters/tmdb/movie-{movie_id}.jpg"
        try:
            if client:
                resp = client.get(site_mid_url, headers=headers)
                if resp.status_code == 200 and len(resp.content) > 1000:
                    return Image.open(io.BytesIO(resp.content)).convert("RGB"), f"OTTTRACKER_MEDIA: movie-{movie_id}.jpg"
            else:
                with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as cli:
                    resp = cli.get(site_mid_url)
                    if resp.status_code == 200 and len(resp.content) > 1000:
                        return Image.open(io.BytesIO(resp.content)).convert("RGB"), f"OTTTRACKER_MEDIA: movie-{movie_id}.jpg"
        except Exception:
            pass

    # 4. Download from TMDB over HTTPS using browser headers
    clean_p_name = Path(clean_p).name
    for size_prefix in ("w780", "original", "w500"):
        tmdb_url = f"https://image.tmdb.org/t/p/{size_prefix}/{clean_p_name}"
        try:
            if client:
                resp = client.get(tmdb_url, headers=headers)
                if resp.status_code == 200 and len(resp.content) > 1000:
                    img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                    return img, f"TMDB_DOWNLOAD ({size_prefix})"
            else:
                with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as cli:
                    resp = cli.get(tmdb_url)
                    if resp.status_code == 200 and len(resp.content) > 1000:
                        img = Image.open(io.BytesIO(resp.content)).convert("RGB")
                        return img, f"TMDB_DOWNLOAD ({size_prefix})"
        except Exception:
            continue

    return None, "DOWNLOAD_FAILED"


def render_official_template_poster(
    source_img: Image.Image,
    output_path: Path,
    language: str,
    year: int | str,
    genres: list[str] | str,
    status_text: str,
    target_w: int = 1000,
    target_h: int = 1500,
) -> Path:
    """Render the official OTT Tracker poster template (full bleed, vignette, badges, brand footer)."""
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

    # 3. Fonts
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    if os.path.exists(win_reg) and os.path.exists(win_bold):
        font_badge = ImageFont.truetype(win_reg, 25)
        font_footer = ImageFont.truetype(win_bold, 23)
    else:
        font_badge = ImageFont.load_default()
        font_footer = ImageFont.load_default()

    # 4. Brand Footer Bar
    footer_h = 54
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text(
        (target_w // 2, target_h - footer_h // 2),
        "OTT Tracker • otttracker.in",
        fill=(240, 245, 255),
        font=font_footer,
        anchor="mm",
    )

    # 5. Badges
    genres_str = ", ".join(genres[:2]) if isinstance(genres, list) else str(genres)
    b1_text = f"[ {language} • {year} • {genres_str} ]"

    b1_bbox = draw.textbbox((0, 0), b1_text, font=font_badge)
    b1_w = b1_bbox[2] - b1_bbox[0] + 44
    b1_h = b1_bbox[3] - b1_bbox[1] + 20

    has_status = bool(status_text and str(status_text).strip() and str(status_text).strip().lower() not in ("none", "unknown"))
    if has_status:
        b2_text = f"[ {str(status_text).strip()} ]"
        b2_bbox = draw.textbbox((0, 0), b2_text, font=font_badge)
        b2_w = b2_bbox[2] - b2_bbox[0] + 44
        b2_h = b2_bbox[3] - b2_bbox[1] + 20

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

    # Badge 2: [ Status Text ] (only when status_text is present)
    if has_status:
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
    out_rgb.save(output_path, format="PNG", optimize=True)
    return output_path
