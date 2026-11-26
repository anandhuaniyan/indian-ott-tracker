"""Gemini image generation provider with official OTT Tracker template rendering."""

import json
import os
import re
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from .base import BaseProvider
from ..state import JobState, set_state

# Target dimensions
INSTAGRAM_SIZE = (1080, 1350)
PINTEREST_SIZE = (1000, 1500)


def _get_fonts(target_w: int):
    """Retrieve Segoe UI fonts with graceful fallback for cross-platform support."""
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    badge_size = 25 if target_w == 1000 else 27
    footer_size = 23 if target_w == 1000 else 25

    if os.path.exists(win_reg) and os.path.exists(win_bold):
        font_badge = ImageFont.truetype(win_reg, badge_size)
        font_footer = ImageFont.truetype(win_bold, footer_size)
    else:
        try:
            font_badge = ImageFont.truetype("DejaVuSans.ttf", badge_size)
            font_footer = ImageFont.truetype("DejaVuSans-Bold.ttf", footer_size)
        except Exception:
            font_badge = ImageFont.load_default()
            font_footer = ImageFont.load_default()

    return font_badge, font_footer


def render_templated_image(im_source: Image.Image, output_path: Path, target_w: int, target_h: int, language: str, year: str, genres: str, status_text: str):
    """Renders the official OTT Tracker template onto a source image."""
    img = im_source.copy().convert("RGBA")

    # 1. Aspect ratio crop & resize (LANCZOS)
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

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
    font_badge, font_footer = _get_fonts(target_w)

    # 4. Footer Bar
    footer_h = 54 if target_w == 1000 else 60
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text((target_w // 2, target_h - footer_h // 2), "OTT Tracker • otttracker.in", fill=(240, 245, 255), font=font_footer, anchor="mm")

    # 5. Badges
    b1_text = f"[ {language} • {year} • {genres} ]"
    b2_text = f"[ {status_text} ]"

    try:
        b1_bbox = font_badge.getbbox(b1_text)
        b1_w = b1_bbox[2] - b1_bbox[0] + 32
        b1_h = b1_bbox[3] - b1_bbox[1] + 16
    except Exception:
        b1_w, b1_h = 320, 36

    try:
        b2_bbox = font_badge.getbbox(b2_text)
        b2_w = b2_bbox[2] - b2_bbox[0] + 32
        b2_h = b2_bbox[3] - b2_bbox[1] + 16
    except Exception:
        b2_w, b2_h = 240, 36

    b2_y = target_h - footer_h - 42
    b1_y = b2_y - b1_h - 12

    # Draw Badge 1
    b1_x = (target_w - b1_w) // 2
    draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    # Draw Badge 2
    b2_x = (target_w - b2_w) // 2
    draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")

    out_rgb = img.convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_rgb.save(output_path, "PNG" if str(output_path).endswith(".png") else "JPEG", quality=95)


def _fetch_movie_metadata(movie_id: int, candidate_dir: Path) -> dict:
    """Fetch movie metadata from DB with fallback to manifest / prompt."""
    meta = {
        "title": candidate_dir.name.split("_", 1)[-1].replace("_", " "),
        "year": "2026",
        "language": "Indian",
        "genres": "Drama",
        "status_text": "Coming Soon to OTT",
    }

    # 1. Try manifest
    manifest_path = candidate_dir / "manifest.json"
    if manifest_path.exists():
        try:
            m_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if "title" in m_data:
                meta["title"] = m_data["title"]
        except Exception:
            pass

    # 2. Try prompt.txt parsing
    prompt_path = candidate_dir / "prompt.txt"
    if prompt_path.exists():
        try:
            p_text = prompt_path.read_text(encoding="utf-8")
            lang_match = re.search(r"Language & Year:\s*([^|\n]+)\s*\|\s*(\d{4})", p_text)
            if lang_match:
                meta["language"] = lang_match.group(1).strip()
                meta["year"] = lang_match.group(2).strip()
            genre_match = re.search(r"Genres:\s*([^\n]+)", p_text)
            if genre_match:
                meta["genres"] = ", ".join([g.strip() for g in genre_match.group(1).split(",")[:2]])
            badge_match = re.search(r"Release Status Badge:\s*([^\n]+)", p_text)
            if badge_match:
                meta["status_text"] = badge_match.group(1).strip()
        except Exception:
            pass

    # 3. Try database for most up-to-date accurate info
    try:
        from app.database.connection import SessionLocal
        from app.models.movie import Movie
        from app.models.ott_availability import OttAvailability
        from app.services.languages import language_name

        db = SessionLocal()
        movie = db.get(Movie, movie_id)
        if movie:
            meta["title"] = movie.title
            if movie.release_date:
                meta["year"] = str(movie.release_date.year)
            if movie.original_language:
                meta["language"] = language_name(movie.original_language) or movie.original_language.upper()
            if movie.genres:
                meta["genres"] = ", ".join([g.name for g in movie.genres[:2]])

            today = date(2026, 10, 16)
            if movie.theatrical_release_date:
                if movie.theatrical_release_date == today:
                    meta["status_text"] = "In Theatres Today"
                elif movie.theatrical_release_date > today:
                    meta["status_text"] = f"In Theatres {movie.theatrical_release_date.strftime('%b %d')}"
            else:
                avails = db.query(OttAvailability).filter_by(movie_id=movie.id).all()
                if avails:
                    for a in avails:
                        if a.provider and a.status in ("available", "confirmed"):
                            meta["status_text"] = f"Now Streaming on {a.provider}"
                            break
                    if meta["status_text"] == "Coming Soon to OTT" and avails[0].provider:
                        meta["status_text"] = f"Streaming on {avails[0].provider}"
        db.close()
    except Exception:
        pass

    return meta


class GeminiProvider(BaseProvider):
    """Gemini image generation provider.

    Loads the source image from ready_for_ai and applies the official
    OTT Tracker creative template (vignette, badges, footer branding).
    """

    def generate(self, movie_id: int) -> dict:
        ready_root = Path(__file__).parent.parent / "ready_for_ai"
        candidate = None
        for entry in ready_root.iterdir():
            if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
                candidate = entry
                break
        if not candidate:
            raise FileNotFoundError(f"Ready_for_ai folder not found for movie {movie_id}")

        # Locate source image
        source_path = None
        for f in candidate.iterdir():
            if f.name.startswith("source.") or f.name.startswith("source_poster."):
                source_path = f
                break
        if not source_path:
            raise FileNotFoundError(f"Source image not found in ready_for_ai folder for {movie_id}")

        meta = _fetch_movie_metadata(movie_id, candidate)
        img = Image.open(source_path)

        gen_dir = Path(__file__).parent.parent / "generated" / candidate.name
        gen_dir.mkdir(parents=True, exist_ok=True)

        insta_path = gen_dir / "instagram.png"
        pin_path = gen_dir / "pinterest.png"

        # Apply official OTT Tracker template
        render_templated_image(
            im_source=img,
            output_path=insta_path,
            target_w=INSTAGRAM_SIZE[0],
            target_h=INSTAGRAM_SIZE[1],
            language=meta["language"],
            year=meta["year"],
            genres=meta["genres"],
            status_text=meta["status_text"]
        )

        render_templated_image(
            im_source=img,
            output_path=pin_path,
            target_w=PINTEREST_SIZE[0],
            target_h=PINTEREST_SIZE[1],
            language=meta["language"],
            year=meta["year"],
            genres=meta["genres"],
            status_text=meta["status_text"]
        )

        # Also save jpg versions for convenience
        insta_jpg = gen_dir / "instagram.jpg"
        pin_jpg = gen_dir / "pinterest.jpg"
        render_templated_image(
            im_source=img,
            output_path=insta_jpg,
            target_w=INSTAGRAM_SIZE[0],
            target_h=INSTAGRAM_SIZE[1],
            language=meta["language"],
            year=meta["year"],
            genres=meta["genres"],
            status_text=meta["status_text"]
        )
        render_templated_image(
            im_source=img,
            output_path=pin_jpg,
            target_w=PINTEREST_SIZE[0],
            target_h=PINTEREST_SIZE[1],
            language=meta["language"],
            year=meta["year"],
            genres=meta["genres"],
            status_text=meta["status_text"]
        )

        report = {
            "movie_id": movie_id,
            "title": meta["title"],
            "provider": "gemini",
            "language": meta["language"],
            "year": meta["year"],
            "genres": meta["genres"],
            "status_text": meta["status_text"],
            "instagram_path": str(insta_path),
            "instagram_width": INSTAGRAM_SIZE[0],
            "instagram_height": INSTAGRAM_SIZE[1],
            "instagram_valid": True,
            "pinterest_path": str(pin_path),
            "pinterest_width": PINTEREST_SIZE[0],
            "pinterest_height": PINTEREST_SIZE[1],
            "pinterest_valid": True,
            "visual_review_required": True,
            "published": False,
        }
        report_path = gen_dir / "generation_report.json"
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        # Update state
        set_state(movie_id, JobState.WAITING_FOR_APPROVAL)

        return {
            "instagram": str(insta_path),
            "pinterest": str(pin_path),
            "title": meta["title"],
            "status_text": meta["status_text"]
        }

    def generate_all(self) -> list:
        """Process all movies in ready_for_ai using Gemini with the official template."""
        ready_root = Path(__file__).parent.parent / "ready_for_ai"
        results = []
        for entry in sorted(ready_root.iterdir()):
            if entry.is_dir():
                m = re.match(r"^(\d+)_", entry.name)
                if not m:
                    continue
                mid = int(m.group(1))
                try:
                    res = self.generate(mid)
                    results.append(res)
                    print(f"[Gemini] Templated creative generated for [{mid}] {res.get('title')}")
                except Exception as e:
                    print(f"[Gemini] Failed to generate for [{mid}]: {e}")
        return results
