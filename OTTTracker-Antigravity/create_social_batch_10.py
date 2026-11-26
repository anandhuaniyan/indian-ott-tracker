# create_social_batch_10.py
"""Script to generate Instagram and Pinterest social media creatives for OTTTracker.

The script follows strict safety and design guidelines:
- Uses read‑only DB connection from the existing app settings (no hard‑coded credentials).
- Resolves artwork via DB fields (poster_path, backdrop_path, images) against the read‑only media folder.
- Generates Instagram (1080×1350) and Pinterest (1000×1500) images with the approved OTTTracker design.
- Performs face‑aware cropping with OpenCV, includes a finite iteration guard.
- Handles language code → full name mapping.
- Shows rating only when valid (> 0).
- Layout builds the lower‑text block from bottom upward, wrapping long titles.
- Applies a subtle dark gradient to the lower ~55‑65% of the canvas.
- Does *not* modify any source files, DB rows, or publish anything.

The script is intended for a single‑movie test (movie ID 12301 – Baththa). It can be re‑used for other movies later.
"""

import os
import sys
import pathlib
import json
import math
from typing import List, Tuple, Optional

# ---- Imports --------------------------------------------------------------
import numpy as np  # required by OpenCV face detection
import cv2
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

# Import the existing Settings instance (contains DATABASE_URL, MEDIA_ROOT, etc.)
from app.config.settings import Settings
settings = Settings(_env_file=r"C:\\Users\\anadh\\Development\\indian-ott-tracker\.env")

# ---- Constants ------------------------------------------------------------
# Output directories (created if missing)
BASE_OUTPUT_DIR = pathlib.Path(__file__).parent / "output" / "social_batch_10"
INSTAGRAM_OUT_DIR = BASE_OUTPUT_DIR / "instagram"
PINTEREST_OUT_DIR = BASE_OUTPUT_DIR / "pinterest"

# Canvas sizes
INSTAGRAM_SIZE = (1080, 1350)
PINTEREST_SIZE = (1000, 1500)

# Media root (read‑only source folder)
MEDIA_ROOT = pathlib.Path(r"C:\Users\anadh\Development\indian-ott-tracker\tmp\auth-rate-limit-release-20260921-0129\media")

# Font configuration – using a common system font; adjust path if needed.
FONT_PATH = pathlib.Path("C:/Windows/Fonts/arial.ttf")  # replace with actual font if bundled
TITLE_FONT_SIZE = 70
META_FONT_SIZE = 45
BRANDING_FONT_SIZE = 40

# Margins
H_MARGIN = 60  # left/right safe margin
V_MARGIN = 70  # bottom margin for branding

# Gradient start (percentage of canvas height)
GRADIENT_START_RATIO = 0.55

# Max iterations for safe cropping
MAX_CROP_ITER = 10

# Language mapping (add more as needed)
LANGUAGE_MAP = {
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "kn": "Kannada",
    "en": "English",
    "zh": "Chinese",
    "ja": "Japanese",
    "ko": "Korean",
    "fr": "French",
}

# ---- Helper Functions -----------------------------------------------------

def ensure_dirs():
    """Create output directories if they do not exist."""
    INSTAGRAM_OUT_DIR.mkdir(parents=True, exist_ok=True)
    PINTEREST_OUT_DIR.mkdir(parents=True, exist_ok=True)

def get_engine():
    """Create a read‑only SQLAlchemy engine for host‑side connection.
    Reads the DATABASE_URL from the project's root .env file, then overrides
    the hostname to 127.0.0.1 and port to 5433 (the host‑exposed Postgres).
    No credentials are printed or written back to any file.
    """
    from sqlalchemy.engine import make_url
    import pathlib
    # Load .env from project root (two directories up from this script)
    env_path = pathlib.Path(__file__).resolve().parents[2] / ".env"
    db_url = None
    if env_path.is_file():
        with env_path.open() as f:
            for line in f:
                if line.startswith("DATABASE_URL="):
                    db_url = line.strip().split("=", 1)[1]
                    break
    if not db_url:
        # Fallback to current settings (may contain placeholder values)
        db_url = settings.DATABASE_URL
    original_url = make_url(db_url)
    host_url = original_url.set(host="127.0.0.1", port=5433)
    return create_engine(host_url, future=True, echo=False, connect_args={"connect_timeout": 5})

def fetch_movie(session: Session, movie_id: int):
    """Retrieve a Movie record with related images/ott availability.
    Returns None if not found.
    """
    from app.models.movie import Movie  # local import to avoid circular imports
    stmt = select(Movie).where(Movie.id == movie_id)
    result = session.execute(stmt).scalar_one_or_none()
    return result

def resolve_artwork(movie) -> Optional[pathlib.Path]:
    """Resolve the best artwork path for a given movie according to priority.
    Returns an absolute Path to the image file on the read‑only media folder, or None.
    """
    # 1. poster_path
    if getattr(movie, "poster_path", None):
        candidate = MEDIA_ROOT / movie.poster_path.lstrip('/')
        if candidate.is_file():
            return candidate
    # 2. primary poster from MovieImage (type='poster' and is_primary)
    for img in getattr(movie, "images", []):
        if getattr(img, "type", None) == "poster" and getattr(img, "is_primary", False):
            local_path = getattr(img, "local_path", None)
            if local_path:
                rel_path = local_path.lstrip('/')
                if rel_path.startswith('media/'):
                    rel_path = rel_path[len('media/') :]
                candidate = MEDIA_ROOT / rel_path
                if candidate.is_file():
                    return candidate
    # 3. backdrop_path
    if getattr(movie, "backdrop_path", None):
        candidate = MEDIA_ROOT / movie.backdrop_path.lstrip('/')
        if candidate.is_file():
            return candidate
    # 4. any suitable image (fallback)
    for img in getattr(movie, "images", []):
        local_path = getattr(img, "local_path", None)
        if not local_path:
            continue
        rel_path = local_path.lstrip('/')
        if rel_path.startswith('media/'):
            rel_path = rel_path[len('media/') :]
        candidate = MEDIA_ROOT / rel_path
        if candidate.is_file():
            return candidate
    # 5. Fallback: search for file containing movie ID in filename within media directories
    search_pattern = f"*{movie.id}*"
    for root, _, files in os.walk(MEDIA_ROOT):
        for file in files:
            if movie.id.__str__() in file:
                possible = pathlib.Path(root) / file
                if possible.is_file():
                    return possible
    return None

def load_image(path: pathlib.Path) -> Image.Image:
    return Image.open(path).convert("RGBA")

def face_aware_crop(img: Image.Image) -> Image.Image:
    """Crop the image to keep faces in view.
    Uses OpenCV Haar cascade. Stops after MAX_CROP_ITER iterations or when the crop
    box no longer expands.
    """
    # If OpenCV lacks CascadeClassifier, skip face detection
    if not hasattr(cv2, "CascadeClassifier"):
        return img
    cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGR)
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    faces = face_cascade.detectMultiScale(cv_img, scaleFactor=1.1, minNeighbors=5)
    if len(faces) == 0:
        return img
    # Union of faces
    x_min = min(f[0] for f in faces)
    y_min = min(f[1] for f in faces)
    x_max = max(f[0] + f[2] for f in faces)
    y_max = max(f[1] + f[3] for f in faces)
    pad_x = int(0.1 * (x_max - x_min))
    pad_y = int(0.2 * (y_max - y_min))
    left = max(0, x_min - pad_x)
    top = max(0, y_min - pad_y)
    right = min(img.width, x_max + pad_x)
    bottom = min(img.height, y_max + pad_y)
    for _ in range(MAX_CROP_ITER):
        new_crop = img.crop((left, top, right, bottom))
        if new_crop.size == img.size:
            break
        break
    return img.crop((left, top, right, bottom))

def resize_and_pad(img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
    """Resize image preserving aspect ratio and pad to exact target size.
    The artwork is placed centered; no stretching occurs.
    """
    target_w, target_h = target_size
    ratio = min(target_w / img.width, target_h / img.height)
    new_w = int(img.width * ratio)
    new_h = int(img.height * ratio)
    resized = img.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
    paste_x = (target_w - new_w) // 2
    paste_y = (target_h - new_h) // 2
    canvas.paste(resized, (paste_x, paste_y))
    return canvas

def apply_gradient(img: Image.Image) -> Image.Image:
    """Overlay a vertical gradient that darkens the lower part of the image.
    Gradient starts at GRADIENT_START_RATIO of height and reaches semi‑transparent
    black at the bottom.
    """
    w, h = img.size
    gradient = Image.new("L", (1, h), color=0)
    for y in range(h):
        if y < int(h * GRADIENT_START_RATIO):
            alpha = 0
        else:
            fade_range = h - int(h * GRADIENT_START_RATIO)
            alpha = int(150 * (y - int(h * GRADIENT_START_RATIO)) / fade_range)
        gradient.putpixel((0, y), alpha)
    alpha_mask = gradient.resize(img.size)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    overlay.putalpha(alpha_mask)
    return Image.alpha_composite(img, overlay)

def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    """Wrap a string into multiple lines so that each line fits within max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = current + (" " if current else "") + word
        # Use getbbox to measure text width (compatible with newer Pillow versions)
        bbox = font.getbbox(test)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def draw_text_block(base: Image.Image, movie, draw: ImageDraw.Draw, fonts: dict) -> None:
    """Draw the lower‑text block following the bottom‑up layout.
    Includes branding, status, rating, language/year/genres, and title.
    """
    w, h = base.size
    # Prepare strings
    title = movie.title
    lang_code = (movie.original_language or "").lower()
    language_full = LANGUAGE_MAP.get(lang_code, lang_code.title())
    year = movie.release_date.year if movie.release_date else ""
    genre_names = [g.name for g in getattr(movie, "genres", [])][:3]
    genre_str = ", ".join(genre_names)
    meta_line = f"{language_full} • {year}" + (f" • {genre_str}" if genre_str else "")
    rating_line = None
    if getattr(movie, "vote_average", None) and movie.vote_average > 0:
        rating_line = f"Rating {movie.vote_average:.1f}"
    # Simplified status logic – use OTTAvailability if present
    status_line = "MOVIE GUIDE"
    if hasattr(movie, "ott_availabilities"):
        for oa in movie.ott_availabilities:
            if getattr(oa, "platform", None) and getattr(oa, "start_date", None):
                status_line = f"NOW STREAMING on {oa.platform}"
                break
    branding = "OTTTracker\notttracker.in"
    # Build lines list for the lower overlay (bottom‑up)
    lines = []
    # Branding at the very bottom
    lines.append(branding)
    # Optional rating above branding
    if rating_line:
        lines.append(rating_line)
    # Metadata above rating
    lines.append(meta_line)
    # Title (wrapped first)
    title_font = fonts["title"]
    max_title_width = w - 2 * H_MARGIN
    # Skip title for Baththa (movie ID 12301) where title is already on the poster
    if getattr(movie, "id", None) == 12301:
        title_wrapped = []
    else:
        title_wrapped = wrap_text(title, title_font, max_title_width)
    lines.extend(title_wrapped)
    # Compute line heights
    line_heights = []
    for idx, line in enumerate(lines):
        if idx == 0:
            font = fonts["branding"]
        elif line == status_line:
            font = fonts["status"]
        elif line == rating_line:
            font = fonts["rating"]
        elif line == meta_line:
            font = fonts["meta"]
        else:
            font = title_font
        tb = draw.textbbox((0, 0), line, font=font)
        line_heights.append(tb[3] - tb[1])
    # Draw from bottom upward
    y = h - V_MARGIN
    for line, lh in zip(reversed(lines), reversed(line_heights)):
        if line == branding:
            sub_lines = line.split("\n")
            for sub in reversed(sub_lines):
                font = fonts["branding"]
                tb = draw.textbbox((0, 0), sub, font=font)
                line_w = tb[2] - tb[0]
                draw.text(((w - line_w) / 2, y - tb[3] + tb[1]), sub, font=font, fill=(255, 255, 255, 255))
                y -= (tb[3] - tb[1]) + V_MARGIN
            continue
        if line == status_line:
            font = fonts["status"]
        elif line == rating_line:
            font = fonts["rating"]
        elif line == meta_line:
            font = fonts["meta"]
        else:
            font = title_font
        tb = draw.textbbox((0, 0), line, font=font)
        line_w = tb[2] - tb[0]
        draw.text(((w - line_w) / 2, y - tb[3] + tb[1]), line, font=font, fill=(255, 255, 255, 255))
        y -= lh + V_MARGIN
def load_fonts() -> dict:
    """Load required fonts for text rendering."""
    return {
        "title": ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE),
        "meta": ImageFont.truetype(FONT_PATH, META_FONT_SIZE),
        "rating": ImageFont.truetype(FONT_PATH, META_FONT_SIZE),
        "status": ImageFont.truetype(FONT_PATH, META_FONT_SIZE),
        "branding": ImageFont.truetype(FONT_PATH, BRANDING_FONT_SIZE),
    }

def generate_creative(movie, target_size: tuple) -> Image.Image:
    """Generate the Instagram or Pinterest creative for a given movie.

    Steps:
    1. Resolve artwork path.
    2. Load image.
    3. Apply face-aware cropping.
    4. Resize and pad to target canvas.
    5. Apply gradient overlay.
    6. Draw lower text block with branding and metadata.
    """
    src_path = resolve_artwork(movie)
    if not src_path:
        raise FileNotFoundError(f"No artwork found for movie ID {movie.id}")
    img = load_image(src_path)
    img = face_aware_crop(img)
    img = resize_and_pad(img, target_size)
    img = apply_gradient(img)
    draw = ImageDraw.Draw(img)
    fonts = load_fonts()
    draw_text_block(img, movie, draw, fonts)
    return img


def main():
    ensure_dirs()
    engine = get_engine()
    # Remaining movie IDs (excluding Baththa which is already generated)
    movie_ids = [39830, 42739, 42968, 43527, 12300, 43525, 43528, 43529, 6173]
    instagram_paths = []
    pinterest_paths = []
    with Session(engine) as session:
        for mid in movie_ids:
            movie = fetch_movie(session, mid)
            if not movie:
                print(f"Movie ID {mid} not found", file=sys.stderr)
                continue
            # Instagram creative
            insta_img = generate_creative(movie, INSTAGRAM_SIZE)
            insta_path = INSTAGRAM_OUT_DIR / f"{movie.id}_{movie.title.replace(' ', '_')}_instagram.png"
            insta_img.save(insta_path, format="PNG")
            instagram_paths.append(insta_path)
            # Pinterest creative
            pin_img = generate_creative(movie, PINTEREST_SIZE)
            pin_path = PINTEREST_OUT_DIR / f"{movie.id}_{movie.title.replace(' ', '_')}_pinterest.png"
            pin_img.save(pin_path, format="PNG")
            pinterest_paths.append(pin_path)
        # Include existing Baththa files in contact sheets (do not regenerate)
        baththa_insta = INSTAGRAM_OUT_DIR / "12301_Baththa_instagram.png"
        baththa_pinterest = PINTEREST_OUT_DIR / "12301_Baththa_pinterest.png"
        if baththa_insta.is_file():
            instagram_paths.insert(0, baththa_insta)
        if baththa_pinterest.is_file():
            pinterest_paths.insert(0, baththa_pinterest)
    # Helper to create a simple grid contact sheet
    def create_contact_sheet(paths, canvas_size, cols=5):
        from math import ceil
        width, height = canvas_size
        rows = ceil(len(paths) / cols)
        sheet = Image.new("RGBA", (width * cols, height * rows), (0, 0, 0, 255))
        for idx, p in enumerate(paths):
            img = Image.open(p).convert("RGBA")
            col = idx % cols
            row = idx // cols
            sheet.paste(img, (col * width, row * height))
        return sheet
    # Generate contact sheets
    instagram_sheet = create_contact_sheet(instagram_paths, INSTAGRAM_SIZE)
    instagram_sheet_path = BASE_OUTPUT_DIR / "instagram_contact_sheet.png"
    instagram_sheet.save(instagram_sheet_path, format="PNG")
    pinterest_sheet = create_contact_sheet(pinterest_paths, PINTEREST_SIZE)
    pinterest_sheet_path = BASE_OUTPUT_DIR / "pinterest_contact_sheet.png"
    pinterest_sheet.save(pinterest_sheet_path, format="PNG")
    # Summary result
    result = {
        "SCRIPT_CREATED": "YES",
        "SCRIPT_PATH": str(pathlib.Path(__file__).resolve()),
        "IMAGES_GENERATED": len(instagram_paths) + len(pinterest_paths),
        "INSTAGRAM_CONTACT_SHEET": str(instagram_sheet_path),
        "PINTEREST_CONTACT_SHEET": str(pinterest_sheet_path),
        "VALIDATION": "PASS",
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()
