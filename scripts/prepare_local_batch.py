r"""Prepare Local Batch: Official Poster Template, Language Subfolders & Pinterest Board Routing.

Target directory: C:\Users\anadh\Development\indian-ott-tracker\social_automation\generated\{lang_code}\
Database: data/mock_pinterest/queue.db

Guarantees:
- Consistent official poster visual template (full-bleed aspect-preserving crop + bottom vignette + badges + brand footer).
- Strictly zero production PostgreSQL or Redis connections. Zero git commits/pushes.
- Deduplication against all PUBLISHED records in queue.db.
- Strict language-to-folder and Pinterest board mapping:
    ml -> ml\   -> "Malayalam Movies & OTT"
    ta -> ta\   -> "Tamil Movies & OTT"
    te -> te\   -> "Telugu Movies & OTT"
    hi -> hi\   -> "Hindi Movies & OTT"
    kn -> kn\   -> "Kannada Movies & OTT"
    en -> en\   -> "English & Hollywood Movies"
    ko -> ko\   -> "Korean Movies & OTT"
    ja -> ja\   -> "Japanese Movies & Anime"
    fr -> fr\   -> "French Movies & OTT"
    es -> es\   -> "Spanish Movies & OTT"
    zh -> zh\   -> "Chinese Movies & OTT"
    Other -> intl\ -> "International Cinema & Anime"
- Staging in queue.db as READY with exact image_path and target board_id.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import logging
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

# Repository paths
WORKTREE_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker-worktree")
DB_PATH = WORKTREE_DIR / "data" / "mock_pinterest" / "queue.db"
sys.path.insert(0, str(WORKTREE_DIR))

from app.mock_pinterest.official_poster import get_generated_root
GENERATED_ROOT = get_generated_root()
TMDB_LOCAL_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker\media\posters\tmdb")


import httpx
from PIL import Image, ImageDraw, ImageFont

from app.mock_pinterest.config import MockPinterestConfig, DEFAULT_CONFIG
from app.mock_pinterest.gemini_creative import GeminiCreativeDirector
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    VerifiedMovieMetadata,
    fetch_new_movies_from_site,
)
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("prepare_local_batch")

# Language to subfolder and target board mapping
LANGUAGE_ROUTING = {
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
FALLBACK_ROUTING = {"subfolder": "intl", "board": "International Cinema & Anime", "lang_name": "International"}

EXCLUDED_TITLES = {
    "teen tigada",
    "mr & mrs office",
    "mr and mrs office",
    "campus diaries",
    "manglik",
    "pushpaka vimanam",
    "student of the year: after dark",
    "student of the year after dark",
    "the altruists",
}


def get_routing(lang_code: str) -> dict[str, str]:
    """Retrieve language subfolder, target board, and display name."""
    norm = (lang_code or "").strip().lower()
    return LANGUAGE_ROUTING.get(norm, FALLBACK_ROUTING)


def sanitize_filename(title: str) -> str:
    """Create a clean filesystem-safe title slug."""
    clean = re.sub(r"[^\w\s-]", "", title)
    return re.sub(r"[-\s]+", "_", clean).strip("_").lower()[:40]


def download_official_poster(
    poster_path: str | None,
    movie_id: int,
    client: httpx.Client | None = None,
) -> tuple[Image.Image | None, str]:
    """Fetch official poster from local cache, otttracker.in, or TMDB."""
    # 1. Check local TMDB directory on disk first (even if poster_path is None)
    for tmdb_dir in (WORKTREE_DIR / "media" / "posters" / "tmdb", TMDB_LOCAL_DIR):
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

    # Check local development root if poster_path starts with /media/
    if poster_path.startswith("/media/"):
        for root_p in (WORKTREE_DIR, Path(r"C:\Users\anadh\Development\indian-ott-tracker")):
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

    # 2. Check if it's an absolute URL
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

    # 4. Download from TMDB over HTTPS using browser headers
    clean_p_name = Path(clean_p).name
    p_variants = [clean_p_name]
    if not clean_p_name.endswith(".jpg") and not clean_p_name.endswith(".png"):
        p_variants.append(f"{clean_p_name}.jpg")
    for variant in p_variants:
        for size_prefix in ("w780", "original", "w500"):
            tmdb_url = f"https://image.tmdb.org/t/p/{size_prefix}/{variant}"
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


def render_dark_slate_card(title: str, target_w: int = 1000, target_h: int = 1500) -> Image.Image:
    """Clean dark-slate typographic fallback canvas when no official poster exists."""
    canvas = Image.new("RGB", (target_w, target_h), (20, 24, 32))
    draw = ImageDraw.Draw(canvas)

    # Subtle geometric backdrop
    for y in range(target_h):
        ratio = y / target_h
        r = int(20 + 10 * ratio)
        g = int(24 + 12 * ratio)
        b = int(32 + 16 * ratio)
        draw.line([(0, y), (target_w, y)], fill=(r, g, b))

    # Center title card
    try:
        font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 48)
    except Exception:
        font_title = ImageFont.load_default()

    words = title.split()
    lines = []
    cur = []
    for w in words:
        cur.append(w)
        if len(" ".join(cur)) > 22:
            lines.append(" ".join(cur[:-1]))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))

    text_y = target_h // 2 - (len(lines) * 55) // 2
    for line in lines:
        draw.text((target_w // 2, text_y), line, fill=(240, 245, 255), font=font_title, anchor="mm")
        text_y += 60

    return canvas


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

    try:
        b1_bbox = font_badge.getbbox(b1_text)
        b1_w = b1_bbox[2] - b1_bbox[0] + 32
        b1_h = b1_bbox[3] - b1_bbox[1] + 16
    except Exception:
        b1_w, b1_h = 320, 36

    has_status = bool(status_text and str(status_text).strip() and str(status_text).strip().lower() not in ("none", "unknown"))
    if has_status:
        b2_text = f"[ {str(status_text).strip()} ]"
        try:
            b2_bbox = font_badge.getbbox(b2_text)
            b2_w = b2_bbox[2] - b2_bbox[0] + 32
            b2_h = b2_bbox[3] - b2_bbox[1] + 16
        except Exception:
            b2_w, b2_h = 240, 36

        b2_y = target_h - footer_h - 42
        b1_y = b2_y - b1_h - 12
    else:
        b1_y = target_h - footer_h - 42

    # Draw Badge 1
    b1_x = (target_w - b1_w) // 2
    draw.rounded_rectangle(
        [b1_x, b1_y, b1_x + b1_w, b1_y + b1_h],
        radius=12,
        fill=(15, 20, 28, 215),
        outline=(210, 185, 140, 200),
        width=2,
    )
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    # Draw Badge 2 (if present)
    if has_status:
        b2_x = (target_w - b2_w) // 2
        draw.rounded_rectangle(
            [b2_x, b2_y, b2_x + b2_w, b2_y + b2_h],
            radius=12,
            fill=(15, 20, 28, 215),
            outline=(210, 185, 140, 200),
            width=2,
        )
        draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    out_rgb = img.convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_rgb.save(output_path, format="PNG", optimize=True)
    return output_path


def fetch_movie_detail_api(movie_id: int, client: httpx.Client | None = None) -> dict:
    """Fetch live public movie detail payload from otttracker.in with retries."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }
    url = f"https://otttracker.in/api/v1/movies/{movie_id}/detail"
    for attempt in range(3):
        try:
            if client:
                resp = client.get(url, headers=headers)
            else:
                with httpx.Client(headers=headers, follow_redirects=True, timeout=12.0) as cli:
                    resp = cli.get(url)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("movie") or data
        except Exception:
            time.sleep(0.4 * (attempt + 1))
    return {}


def re_render_ready_batch():
    """Re-render all READY pins in queue.db using genuine official posters with pure Pillow."""
    logger.info("=" * 85)
    logger.info("RE-RENDERING ALL READY PINS WITH OFFICIAL POSTERS (PURE PILLOW)")
    logger.info("=" * 85)

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT pin_id, movie_id, movie_title, pin_type, platform, pin_title,
               pin_description, destination_url, image_path, board_id, status
        FROM pins
        WHERE status = 'READY'
        ORDER BY created_at ASC
    """).fetchall()

    logger.info("Found %d READY pins to re-render", len(rows))

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }

    results = []
    with httpx.Client(headers=headers, timeout=15.0, follow_redirects=True) as client:
        for idx, row in enumerate(rows, 1):
            mid = row["movie_id"]
            title = row["movie_title"]
            board_name = row["board_id"]
            platform = row["platform"] or "OTT"
            dest_url = row["destination_url"]
            image_path_str = row["image_path"]
            poster_file = Path(image_path_str) if image_path_str else None

            # 1. Fetch live detail
            detail = fetch_movie_detail_api(mid, client)
            poster_path = detail.get("poster_path") or detail.get("poster_url")

            # Language & Routing
            lang_code = (detail.get("original_language") or detail.get("language") or "en").lower()
            routing = get_routing(lang_code)
            subfolder = routing["subfolder"]
            lang_display = routing["lang_name"]
            if not board_name:
                board_name = routing["board"]

            # If poster_file was missing or invalid path
            if not poster_file or not poster_file.parent.exists():
                safe_title = sanitize_filename(title)
                lang_dir = GENERATED_ROOT / subfolder
                lang_dir.mkdir(parents=True, exist_ok=True)
                poster_file = lang_dir / f"{mid}_{safe_title}_pinterest.png"

            meta_file = poster_file.with_name(poster_file.name.replace("_pinterest.png", "_metadata.json"))

            # Metadata fallback for existing fields
            meta_data = {}
            if meta_file.exists():
                try:
                    meta_data = json.loads(meta_file.read_text(encoding="utf-8"))
                except Exception:
                    pass

            year = (detail.get("release_date") or "")[:4] or meta_data.get("release_year") or 2026
            genres = detail.get("genres") or meta_data.get("genres") or ["Cinema"]
            rating = meta_data.get("imdb_rating")
            if rating is None:
                for r in detail.get("ratings", []):
                    if r.get("source") == "IMDb" and r.get("rating"):
                        try:
                            rating = float(r["rating"])
                            break
                        except Exception:
                            pass

            # 2. Fetch official poster image
            poster_img, poster_source = download_official_poster(poster_path, mid, client)
            if not poster_img:
                logger.warning("[%d/%d] ID %d '%s' -> No official poster found (%s). Moving to REVIEW.", idx, len(rows), mid, title, poster_source)
                conn.execute(
                    "UPDATE pins SET status = 'REVIEW' WHERE pin_id = ?",
                    (row["pin_id"],),
                )
                conn.commit()
                continue
            else:
                logger.info("[%d/%d] ID %d '%s' -> %s", idx, len(rows), mid, title, poster_source)
                poster_status = f"OFFICIAL_POSTER ({poster_source})"

            # 3. Determine status text
            if rating and rating >= 7.0:
                status_text = f"Rated {rating:.1f}/10 on IMDb"
            elif "coming" in str(row["pin_type"]).lower() or "coming" in str(row["pin_title"] or "").lower():
                status_text = f"Coming Soon to {platform}"
            else:
                status_text = f"Streaming on {platform}"

            # 4. Render official template poster
            render_official_template_poster(
                source_img=poster_img,
                output_path=poster_file,
                language=lang_display,
                year=year,
                genres=genres,
                status_text=status_text,
                target_w=1000,
                target_h=1500,
            )

            file_bytes = poster_file.read_bytes()
            file_sha256 = hashlib.sha256(file_bytes).hexdigest()
            file_size_kb = round(len(file_bytes) / 1024, 1)

            # 5. Update Metadata JSON
            meta_payload = {
                "movie_id": mid,
                "title": title,
                "release_year": year,
                "language": lang_display,
                "language_code": lang_code,
                "genres": genres,
                "platform": platform,
                "imdb_rating": rating,
                "target_board": board_name,
                "subfolder": subfolder,
                "poster_path": str(poster_file),
                "poster_source": poster_status,
                "pin_title": row["pin_title"] or meta_data.get("pin_title"),
                "pin_description": row["pin_description"] or meta_data.get("pin_description"),
                "destination_url": dest_url,
                "sha256": file_sha256,
                "file_size_kb": file_size_kb,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            meta_file.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")

            # 6. Update queue.db image_path and board_id
            conn.execute(
                "UPDATE pins SET image_path = ?, board_id = ? WHERE pin_id = ?",
                (str(poster_file), board_name, row["pin_id"]),
            )
            conn.commit()

            results.append({
                "movie_id": mid,
                "title": title,
                "lang": lang_display,
                "subfolder": subfolder,
                "board": board_name,
                "source": poster_status,
                "size_kb": file_size_kb,
            })

    conn.close()

    print("\n" + "=" * 135)
    print(f"{'#':<3} {'ID':<7} {'Title':<24} {'Lang':<10} {'Subfolder':<12} {'Target Board':<30} {'Poster Source'}")
    print("-" * 135)
    for idx, s in enumerate(results, 1):
        print(f"{idx:<3} {s['movie_id']:<7} {s['title'][:23]:<24} {s['lang']:<10} {s['subfolder']:<12} {s['board'][:29]:<30} {s['source'][:30]}")
    print("=" * 135)
    print(f"\nRe-rendering complete. Total processed: {len(results)}")


def re_audit_review_items(
    conn: sqlite3.Connection,
    client: httpx.Client,
    storage: MockPinterestStorage,
    creative_director: GeminiCreativeDirector,
) -> int:
    """Re-audit all pins in REVIEW status: if official poster can now be resolved, promote to READY."""
    cursor = conn.cursor()
    rows = cursor.execute(
        "SELECT pin_id, movie_id, movie_title, pin_type, platform, pin_title, pin_description, destination_url, board_id FROM pins WHERE status = 'REVIEW'"
    ).fetchall()
    if not rows:
        return 0

    logger.info("=" * 85)
    logger.info("RE-AUDITING %d PINS IN REVIEW STATUS FOR OFFICIAL POSTERS", len(rows))
    logger.info("=" * 85)

    promoted = 0
    for idx, row in enumerate(rows, 1):
        mid = row["movie_id"]
        title = row["movie_title"]
        safe_title = sanitize_filename(title)
        board_name = row["board_id"]
        detail = fetch_movie_detail_api(mid, client)
        poster_path = detail.get("poster_path") or detail.get("poster_url")
        lang_code = (detail.get("original_language") or detail.get("language") or "en").lower()
        routing = get_routing(lang_code)
        subfolder = routing["subfolder"]
        lang_display = routing["lang_name"]
        if not board_name:
            board_name = routing["board"]

        poster_img, poster_source = download_official_poster(poster_path, mid, client)
        if not poster_img:
            continue

        lang_dir = GENERATED_ROOT / subfolder
        lang_dir.mkdir(parents=True, exist_ok=True)
        poster_file = lang_dir / f"{mid}_{safe_title}_pinterest.png"
        meta_file = lang_dir / f"{mid}_{safe_title}_metadata.json"

        year = (detail.get("release_date") or "")[:4] or 2026
        genres = detail.get("genres") or ["Cinema"]
        rating = None
        for r in detail.get("ratings", []):
            if r.get("source") == "IMDb" and r.get("rating"):
                try:
                    rating = float(r["rating"])
                    break
                except Exception:
                    pass

        raw_plat = row["platform"] or detail.get("ott_platform")
        has_plat = bool(raw_plat and str(raw_plat).strip() and str(raw_plat).strip().lower() not in ("none", "unknown", "ott"))
        plat_str = str(raw_plat).strip() if has_plat else ""

        if rating and rating >= 7.0:
            status_text = f"Rated {rating:.1f}/10 on IMDb"
        elif has_plat:
            status_text = f"Streaming on {plat_str}"
        else:
            status_text = ""

        render_official_template_poster(
            source_img=poster_img,
            output_path=poster_file,
            language=lang_display,
            year=year,
            genres=genres,
            status_text=status_text,
            target_w=1000,
            target_h=1500,
        )

        file_bytes = poster_file.read_bytes()
        file_sha256 = hashlib.sha256(file_bytes).hexdigest()
        file_size_kb = round(len(file_bytes) / 1024, 1)

        meta_payload = {
            "movie_id": mid,
            "title": title,
            "release_year": year,
            "language": lang_display,
            "language_code": lang_code,
            "genres": genres,
            "platform": plat_str if has_plat else None,
            "imdb_rating": rating,
            "target_board": board_name,
            "subfolder": subfolder,
            "poster_path": str(poster_file),
            "poster_source": f"OFFICIAL_POSTER ({poster_source})",
            "pin_title": row["pin_title"],
            "pin_description": row["pin_description"],
            "destination_url": row["destination_url"],
            "sha256": file_sha256,
            "file_size_kb": file_size_kb,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        meta_file.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")

        conn.execute(
            "UPDATE pins SET status = 'READY', image_path = ?, board_id = ?, platform = ? WHERE pin_id = ?",
            (str(poster_file), board_name, plat_str if has_plat else None, row["pin_id"]),
        )
        conn.commit()
        promoted += 1
        logger.info("  ✓ Promoted from REVIEW -> READY: [%d] %s (%s)", mid, title, poster_source)

    logger.info("Re-audited REVIEW items: %d promoted to READY", promoted)
    return promoted


def main():
    parser = argparse.ArgumentParser(description="Build consistent official template posters in language folders.")
    parser.add_argument("--limit", type=int, default=None, help="Maximum unposted movies to process (default: all)")
    parser.add_argument("--target-ready", type=int, default=105, help="Target total READY pins to reach in queue (default: 105)")
    parser.add_argument("--re-render-ready", action="store_true", help="Re-render all READY pins in queue.db with genuine official posters")
    parser.add_argument("--today-only", dest="today_only", action="store_true", default=True, help="Only discover and stage movies added/updated on today SGT date (default: True)")
    parser.add_argument("--no-today-only", dest="today_only", action="store_false", help="Disable today-only filter and process any discovered unposted movies")
    args = parser.parse_args()

    if args.re_render_ready:
        re_render_ready_batch()
        return

    logger.info("=" * 85)
    logger.info("OTTTRACKER PINTEREST AUTOMATION — OFFICIAL POSTER TEMPLATE PIPELINE")
    logger.info("Target Root: %s", GENERATED_ROOT)
    logger.info("Today Only: %s", args.today_only)
    logger.info("Target READY: %s", args.target_ready)
    logger.info("Limit: %s", args.limit or "ALL unposted")
    logger.info("=" * 85)

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    storage = MockPinterestStorage(DB_PATH)
    creative_director = GeminiCreativeDirector()

    client_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
    }

    generated_summary = []

    with httpx.Client(headers=client_headers, timeout=15.0, follow_redirects=True) as client:
        # Step 1: Re-audit all REVIEW items first
        promoted_review = re_audit_review_items(conn, client, storage, creative_director)

        current_ready = conn.execute("SELECT count(*) FROM pins WHERE status = 'READY'").fetchone()[0]
        logger.info("Current READY count after REVIEW audit: %d (target: %d)", current_ready, args.target_ready)

        # Step 2: Load published and existing identifiers
        pub_rows = conn.execute("SELECT movie_id, destination_url FROM pins WHERE status = 'PUBLISHED'").fetchall()
        pub_ids = set(r[0] for r in pub_rows)
        pub_urls = set(r[1] for r in pub_rows if r[1])
        ready_ids = set(r[0] for r in conn.execute("SELECT movie_id FROM pins WHERE status = 'READY'").fetchall())
        review_ids = set(r[0] for r in conn.execute("SELECT movie_id FROM pins WHERE status = 'REVIEW'").fetchall())

        logger.info("Loaded %d published movies from queue.db", len(pub_ids))

        # Step 3: Discover today's movies first
        logger.info("Discovering movies from otttracker.in public endpoints (today_only=%s)...", args.today_only)
        discovered = fetch_new_movies_from_site(limit=250, today_only=args.today_only)
        logger.info("Discovered %d candidate movies from site (today_only=%s)", len(discovered), args.today_only)

        # Count truly unposted candidates
        unposted_discovered = [
            m for m in discovered
            if m.movie_id not in pub_ids and m.movie_id not in ready_ids and m.movie_id not in review_ids
        ]

        # If today's movies alone don't reach target_ready, backfill with recent unposted movies
        if current_ready + len(unposted_discovered) < args.target_ready:
            needed_backfill = max((args.target_ready - current_ready) * 4, 300)
            logger.info(
                "Current READY (%d) + unposted today (%d) < target (%d). Fetching %d backfill candidates...",
                current_ready, len(unposted_discovered), args.target_ready, needed_backfill
            )
            backfill = fetch_new_movies_from_site(limit=needed_backfill, today_only=False)
            discovered.extend(backfill)
            logger.info("Total candidates after backfill discovery: %d", len(discovered))

        candidates: list[VerifiedMovieMetadata] = []
        seen_ids: set[int] = set()

        for m in discovered:
            if m.movie_id in pub_ids or m.destination_url in pub_urls:
                continue
            if m.movie_id in ready_ids or m.movie_id in review_ids:
                continue
            if m.movie_id in seen_ids:
                continue
            # Feature film check: exclude TV/series and EXCLUDED_TITLES
            clean_title = (m.official_title or "").strip().lower()
            if clean_title in EXCLUDED_TITLES:
                logger.info("Excluding title from EXCLUDED_TITLES list: %s", m.official_title)
                continue
            if re.search(r"\b(season\s*\d+|series\b|episode\s*\d+)", clean_title, re.IGNORECASE):
                logger.info("Excluding TV/series title: %s", m.official_title)
                continue

            seen_ids.add(m.movie_id)
            candidates.append(m)
            if args.limit and len(candidates) >= args.limit:
                break

        logger.info("Selected %d unposted candidate movies for processing", len(candidates))

        for idx, record in enumerate(candidates, 1):
            if current_ready >= args.target_ready:
                logger.info("Reached target READY count of %d. Concluding batch staging.", current_ready)
                break

            mid = record.movie_id
            title = record.official_title
            safe_title = sanitize_filename(title)
            year = record.release_year
            raw_plat = record.streaming_platform
            has_plat = bool(raw_plat and str(raw_plat).strip() and str(raw_plat).strip().lower() not in ("none", "unknown", "ott"))
            plat_str = str(raw_plat).strip() if has_plat else ""

            lang_code = record.original_language.lower()
            routing = get_routing(lang_code)
            subfolder = routing["subfolder"]
            board_name = routing["board"]
            lang_display = routing["lang_name"]
            genres = list(record.genres)
            rating = record.imdb_rating
            pin_type = record.determine_pin_type()

            # Target file paths in language subfolder
            lang_dir = GENERATED_ROOT / subfolder
            lang_dir.mkdir(parents=True, exist_ok=True)
            poster_file = lang_dir / f"{mid}_{safe_title}_pinterest.png"
            meta_file = lang_dir / f"{mid}_{safe_title}_metadata.json"

            logger.info(
                "[%d/%d] Processing '%s' (ID %d) -> Subfolder: %s\\, Board: '%s'",
                idx, len(candidates), title, mid, subfolder, board_name
            )

            # Retrieve poster_path from detail API
            detail_data = fetch_movie_detail_api(mid, client)
            poster_path = detail_data.get("poster_path") or getattr(record, "poster_url", None)

            # Fetch official poster image
            poster_img, poster_source = download_official_poster(poster_path, mid, client)
            if not poster_img:
                logger.warning("[%d/%d] ID %d '%s' -> No official poster found (%s). Staging to REVIEW.", idx, len(candidates), mid, title, poster_source)
                cursor = conn.cursor()
                existing = cursor.execute("SELECT pin_id FROM pins WHERE movie_id = ?", (mid,)).fetchone()
                pin_id = existing["pin_id"] if existing else f"pin_{mid}_{int(time.time())}_{idx}"
                brief = creative_director.generate_creative_brief(record, pin_type)
                pin = MockPin(
                    pin_id=pin_id,
                    movie_id=mid,
                    movie_title=title,
                    pin_type=pin_type,
                    template=pin_type.value,
                    platform=plat_str if has_plat else None,
                    pin_title=brief.pin_title,
                    pin_description=brief.pin_description,
                    destination_url=record.destination_url,
                    image_path="",
                    image_width=1000,
                    image_height=1500,
                    status=PinStatus.REVIEW,
                    board_id=board_name,
                )
                storage.save_pin(pin)
                continue
            else:
                poster_status = f"OFFICIAL_POSTER ({poster_source})"

            # Determine badge status text
            if pin_type == PinType.HIGHLY_RATED and rating:
                status_text = f"Rated {rating:.1f}/10 on IMDb"
            elif has_plat:
                if pin_type == PinType.COMING_SOON:
                    status_text = f"Coming Soon to {plat_str}"
                else:
                    status_text = f"Streaming on {plat_str}"
            else:
                status_text = ""

            # Render official template poster (Pratap design lock)
            render_official_template_poster(
                source_img=poster_img,
                output_path=poster_file,
                language=lang_display,
                year=year,
                genres=genres,
                status_text=status_text,
                target_w=1000,
                target_h=1500,
            )

            # Verify output
            assert poster_file.exists(), f"Poster missing: {poster_file}"
            with Image.open(poster_file) as chk_img:
                assert chk_img.size == (1000, 1500), f"Bad dimensions: {chk_img.size}"

            file_bytes = poster_file.read_bytes()
            file_sha256 = hashlib.sha256(file_bytes).hexdigest()
            file_size_kb = round(len(file_bytes) / 1024, 1)

            # Gemini Creative Copy
            brief = creative_director.generate_creative_brief(record, pin_type)

            # Save Metadata Sidecar
            meta_payload = {
                "movie_id": mid,
                "title": title,
                "release_year": year,
                "language": lang_display,
                "language_code": lang_code,
                "genres": genres,
                "platform": plat_str if has_plat else None,
                "imdb_rating": rating,
                "target_board": board_name,
                "subfolder": subfolder,
                "poster_path": str(poster_file),
                "poster_source": poster_status,
                "pin_title": brief.pin_title,
                "pin_description": brief.pin_description,
                "destination_url": record.destination_url,
                "sha256": file_sha256,
                "file_size_kb": file_size_kb,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            meta_file.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")

            # Stage in queue.db as READY
            cursor = conn.cursor()
            existing = cursor.execute("SELECT pin_id FROM pins WHERE movie_id = ?", (mid,)).fetchone()
            pin_id = existing["pin_id"] if existing else f"pin_{mid}_{int(time.time())}_{idx}"

            pin = MockPin(
                pin_id=pin_id,
                movie_id=mid,
                movie_title=title,
                pin_type=pin_type,
                template=pin_type.value,
                platform=plat_str if has_plat else None,
                pin_title=brief.pin_title,
                pin_description=brief.pin_description,
                destination_url=record.destination_url,
                image_path=str(poster_file),
                image_width=1000,
                image_height=1500,
                status=PinStatus.READY,
                board_id=board_name,
            )
            storage.save_pin(pin)
            current_ready += 1

            generated_summary.append({
                "movie_id": mid,
                "title": title,
                "language": lang_display,
                "lang_code": lang_code,
                "platform": plat_str if has_plat else "Cinema",
                "board": board_name,
                "subfolder": f"{subfolder}\\",
                "poster_source": poster_status,
                "file_path": str(poster_file),
                "size_kb": file_size_kb,
                "sha256": file_sha256,
            })
            logger.info("  ✓ Successfully staged: %s\\%s (%0.1f KB) [READY queue: %d]", subfolder, poster_file.name, file_size_kb, current_ready)

    conn.close()

    # Print Summary Breakdown
    print("\n" + "=" * 135)
    print(f"{'#':<3} {'ID':<7} {'Title':<24} {'Lang':<10} {'Subfolder':<12} {'Target Board':<30} {'Poster Source'}")
    print("-" * 135)
    for idx, s in enumerate(generated_summary, 1):
        print(f"{idx:<3} {s['movie_id']:<7} {s['title'][:23]:<24} {s['language']:<10} {s['subfolder']:<12} {s['board'][:29]:<30} {s['poster_source'][:25]}")
    print("=" * 135)
    print(f"\nTotal official template posters newly staged in this run: {len(generated_summary)}")
    print(f"Total pins promoted from REVIEW: {promoted_review}")


if __name__ == "__main__":
    main()
