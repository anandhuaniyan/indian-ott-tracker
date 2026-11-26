import os
from pathlib import Path
from PIL import Image, ImageOps

from ..collector import run as collector_run
from ..state import JobState, set_state, get_state

# Desired dimensions
INSTAGRAM_SIZE = (1080, 1350)
PINTEREST_SIZE = (1000, 1500)

def _load_source_image(ready_dir: Path) -> Path:
    # Find the source image file (named source.*)
    for file in ready_dir.iterdir():
        if file.name.startswith('source.'):
            return file
    raise FileNotFoundError('Source image not found in ready_for_ai folder')

def _resize_and_pad(img: Image.Image, target: tuple[int, int]) -> Image.Image:
    """Resize image preserving aspect ratio and pad to target size.
    Uses ImageOps.pad which scales and adds padding (default black).
    """
    return ImageOps.pad(img, target, method=Image.LANCZOS, color=(0, 0, 0))

def generate_creatives(movie_id: int):
    """Generate Instagram and Pinterest creatives for a movie.
    Reads the ready_for_ai folder, creates generated folder, saves resized images.
    Updates job state accordingly.
    """
    # Ensure the collector package exists (idempotent)
    collector_run(movie_id)
    # Locate the ready_for_ai folder for this movie
    ready_root = Path(__file__).parent.parent / 'ready_for_ai'
    candidate = None
    for entry in ready_root.iterdir():
        if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
            candidate = entry
            break
    if not candidate:
        raise FileNotFoundError('Ready_for_ai folder not found for movie')
    source_path = _load_source_image(candidate)
    img = Image.open(source_path)
    # Create generated folder at project root
    gen_dir = Path(__file__).parent.parent / 'generated' / candidate.name
    gen_dir.mkdir(parents=True, exist_ok=True)
    # Instagram
    insta_img = _resize_and_pad(img, INSTAGRAM_SIZE)
    insta_path = gen_dir / 'instagram.png'
    insta_img.save(insta_path, format='PNG')
    # Pinterest
    pin_img = _resize_and_pad(img, PINTEREST_SIZE)
    pin_path = gen_dir / 'pinterest.png'
    pin_img.save(pin_path, format='PNG')
    # Update state to waiting for approval
    set_state(movie_id, JobState.WAITING_FOR_APPROVAL)
    return {
        'instagram': str(insta_path),
        'pinterest': str(pin_path)
    }
