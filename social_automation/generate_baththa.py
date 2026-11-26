import os
from pathlib import Path
from PIL import Image, ImageOps

# Paths
PROJECT_ROOT = Path(r"C:/Users/anadh/Development/indian-ott-tracker")
SOURCE_IMAGE = PROJECT_ROOT / r"tmp/auth-rate-limit-release-20260921-0129/media/posters/tmdb/movie-12301.jpg"
OUTPUT_ROOT = PROJECT_ROOT / r"OTTTracker-Antigravity/output/social_ai_generated"
INSTAGRAM_DIR = OUTPUT_ROOT / "instagram"
PINTEREST_DIR = OUTPUT_ROOT / "pinterest"

# Ensure output dirs exist
INSTAGRAM_DIR.mkdir(parents=True, exist_ok=True)
PINTEREST_DIR.mkdir(parents=True, exist_ok=True)

# Target dimensions
INSTAGRAM_SIZE = (1080, 1350)
PINTEREST_SIZE = (1000, 1500)

def resize_and_pad(img: Image.Image, target: tuple[int, int]) -> Image.Image:
    """Resize image preserving aspect ratio and pad to target size using black background."""
    return ImageOps.pad(img, target, method=Image.LANCZOS, color=(0, 0, 0))

if not SOURCE_IMAGE.is_file():
    raise FileNotFoundError(f"Source image not found: {SOURCE_IMAGE}")

img = Image.open(SOURCE_IMAGE)

# Instagram creative
insta_img = resize_and_pad(img, INSTAGRAM_SIZE)
insta_path = INSTAGRAM_DIR / "12301_Baththa_instagram.png"
insta_img.save(insta_path, format="PNG")

# Pinterest creative
pin_img = resize_and_pad(img, PINTEREST_SIZE)
pin_path = PINTEREST_DIR / "12301_Baththa_pinterest.png"
pin_img.save(pin_path, format="PNG")

print("Created creatives:")
print(insta_path)
print(pin_path)
