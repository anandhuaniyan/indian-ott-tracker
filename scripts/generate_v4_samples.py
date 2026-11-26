import os
import sys
from datetime import date, timedelta
from pathlib import Path
import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure project path is on sys.path
PROJECT_ROOT = Path("/app")
sys.path.insert(0, str(PROJECT_ROOT))

from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.pinterest import PinterestPin
from app.database.connection import SessionLocal
from app.services.pinterest.pin_generator import generate_pin
from app.config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OUTPUT_ROOT = Path(r"/tmp/v4_output")
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

from sqlalchemy.exc import OperationalError

# Attempt to create a DB session; fallback to None if connection fails
try:
    session = SessionLocal()
except OperationalError as db_err:
    logger.error(f"Database connection failed: {db_err}. Proceeding without DB updates.")
    session = None

TODAY = date.today()

def get_movie_by_state(state: str):
    """Return a movie instance representing the requested state.

    state options: now_streaming, future_ott, recent_theatrical, future_theatrical, theatrical_unknown
    """
    if state == "now_streaming":
        return (
            session.query(Movie)
            .join(OttAvailability)
            .filter(OttAvailability.ott_release_date <= TODAY)
            .filter(OttAvailability.status.in_(["available", "confirmed"]))
            .order_by(Movie.popularity.desc().nullslast())
            .first()
        )
    if state == "future_ott":
        return (
            session.query(Movie)
            .join(OttAvailability)
            .filter(OttAvailability.ott_release_date > TODAY)
            .filter(OttAvailability.status.in_(["available", "confirmed"]))
            .order_by(Movie.popularity.desc().nullslast())
            .first()
        )
    if state == "recent_theatrical":
        recent_start = TODAY - timedelta(days=30)
        return (
            session.query(Movie)
            .filter(Movie.theatrical_release_date != None)
            .filter(Movie.theatrical_release_date >= recent_start)
            .filter(~Movie.ott_availabilities.any())
            .order_by(Movie.popularity.desc().nullslast())
            .first()
        )
    if state == "future_theatrical":
        return (
            session.query(Movie)
            .filter(Movie.theatrical_release_date > TODAY)
            .filter(~Movie.ott_availabilities.any())
            .order_by(Movie.popularity.desc().nullslast())
            .first()
        )
    if state == "theatrical_unknown":
        return (
            session.query(Movie)
            .filter(Movie.theatrical_release_date != None)
            .filter(Movie.theatrical_release_date < TODAY)
            .filter(~Movie.ott_availabilities.any())
            .order_by(Movie.popularity.desc().nullslast())
            .first()
        )
    return None

states = ["now_streaming", "future_ott", "recent_theatrical", "future_theatrical", "theatrical_unknown"]
generated_paths = []

for state in states:
    movie = get_movie_by_state(state)
    if not movie:
        logger.warning(f"No movie found for state {state}")
        continue
    movie_dict = {
        "id": movie.id,
        "title": movie.title,
        "original_title": movie.original_title,
        "original_language": movie.original_language,
        "release_date": movie.release_date.year if movie.release_date else None,
        "genres": [g.name for g in (movie.genres or [])[:3]],
        "ott_platform": None,
        "ott_release_date": None,
        "vote_average": movie.vote_average,
    }
    if movie.ott_availabilities:
        avail = max(movie.ott_availabilities, key=lambda a: a.ott_release_date or date.min)
        movie_dict["ott_platform"] = avail.provider
        movie_dict["ott_release_date"] = avail.ott_release_date.isoformat() if avail.ott_release_date else None
    template_name = state.upper()
    poster_path = None
    for img in movie.images:
        if img.image_type == "poster" and img.local_path:
            poster_path = Path(settings.MEDIA_ROOT).parent / img.local_path.lstrip("/")
            break
    if poster_path and not poster_path.exists():
        poster_path = None
    output_path, rel_path = generate_pin(
        movie=movie_dict,
        template_name=template_name,
        artwork_path=str(poster_path) if poster_path else None,
        artwork_source="poster" if poster_path else "branded_only",
        output_dir=str(OUTPUT_ROOT),
    )
    generated_paths.append((movie.id, output_path))
    pin = (
        session.query(PinterestPin)
        .filter_by(movie_id=movie.id, pin_type=template_name, platform=movie_dict.get("ott_platform"))
        .first()
    )
    if not pin:
        pin = PinterestPin(
            movie_id=movie.id,
            pin_type=template_name,
            template=template_name,
            pin_title=movie.title,
            pin_description="Generated V4 pin",
            destination_url=settings.SITE_URL,
            image_path=rel_path,
            status="NEEDS_REVIEW",
        )
        session.add(pin)
    else:
        pin.image_path = rel_path
        pin.status = "NEEDS_REVIEW"
    session.commit()
    logger.info(f"Generated {template_name} pin for movie {movie.id} at {output_path}")

if generated_paths:
    from PIL import Image
    thumb_w, thumb_h = 300, 450
    cols = 3
    rows = (len(generated_paths) + cols - 1) // cols
    sheet_w = cols * thumb_w + (cols + 1) * 20
    sheet_h = rows * thumb_h + (rows + 1) * 20
    sheet = Image.new("RGB", (sheet_w, sheet_h), (30, 30, 40))
    for idx, (mid, path) in enumerate(generated_paths):
        img = Image.open(path).convert("RGB")
        img.thumbnail((thumb_w, thumb_h), Image.LANCZOS)
        col = idx % cols
        row = idx // cols
        x = 20 + col * (thumb_w + 20)
        y = 20 + row * (thumb_h + 20)
        sheet.paste(img, (x, y))
    sheet_path = OUTPUT_ROOT / "contact_sheet.jpg"
    sheet.save(sheet_path, quality=85)
    logger.info(f"Contact sheet saved to {sheet_path}")
else:
    logger.error("No pins generated; contact sheet not created.")
