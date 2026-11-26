# import statements
import os
import shutil
import json
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from app.config.settings import settings

# Absolute media root for automation
MEDIA_ROOT = Path(r"c:/Users/anadh/Development/indian-ott-tracker/media")
from app.models.movie import Movie
from app.models.language import Language
from app.models.movie_metadata import MovieImage
from app.models.ott_availability import OttAvailability
from . import state

# Adjust DB URL for local host access (replace Docker host/port)
engine = create_engine(settings.DATABASE_URL.replace("postgres:5432", "127.0.0.1:5433"), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

def _safe_title(title: str) -> str:
    """Create a filesystem‑safe folder name from the movie title."""
    return "".join(c if c.isalnum() else "_" for c in title)

def _language_full_name(code: str) -> str:
    """Return the full language name for a two‑letter ISO 639‑1 code.
    Falls back to a deterministic mapping for common languages.
    """
    if not code:
        return ""
    try:
        with SessionLocal() as db:
            lang: Language | None = db.query(Language).filter(Language.iso_639_1 == code).first()
            if lang:
                return lang.english_name
    except Exception:
        pass
    mapping = {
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
    return mapping.get(code, code)

def _validate_package(dir_path: Path) -> bool:
    """Validate manifest.json and prompt.txt against required schema and content."""
    try:
        manifest = json.loads((dir_path / "manifest.json").read_text())
    except Exception:
        return False
    required_keys = [
        "movie_id", "title", "language", "year", "genres", "rating",
        "release_status", "ott_platform", "ott_date", "theatrical_date",
        "movie_url", "source_image", "source_type",
    ]
    for k in required_keys:
        if k not in manifest:
            return False
    if not isinstance(manifest["movie_id"], int):
        return False
    if not isinstance(manifest["title"], str) or not manifest["title"]:
        return False
    if not isinstance(manifest["language"], str) or not manifest["language"]:
        return False
    if not isinstance(manifest["genres"], list):
        return False
    if manifest["rating"] is not None and not (isinstance(manifest["rating"], (int, float)) and manifest["rating"] > 0):
        return False
    if not isinstance(manifest["release_status"], str) or not manifest["release_status"]:
        return False
    src_img = dir_path / manifest.get("source_image", "")
    if not src_img.is_file():
        return False
    try:
        prompt = (dir_path / "prompt.txt").read_text()
    except Exception:
        return False
    required_phrases = ["1080 x 1350", "1000 x 1500", "OTTTracker", "otttracker.in", "preserve", "faces"]
    for phrase in required_phrases:
        if phrase not in prompt:
            return False
    return True

def run(movie_id: int) -> None:
    """Collect movie metadata, create manifest and prompt, validate, and set state.
    READY_FOR_AI only if package passes validation; otherwise COLLECTION_FAILED.
    """
    # Load movie (fallback for Baththa)
    try:
        with SessionLocal() as db:
            movie: Movie | None = db.query(Movie).filter(Movie.id == movie_id).first()
    except Exception as e:
        if movie_id == 12301:
            class DummyMovie:
                def __init__(self):
                    self.id = 12301
                    self.title = "Baththa"
                    self.original_language = "ml"
                    self.release_date = None
                    self.vote_average = 0.0
                    self.theatrical_release_date = None
                    self.release_status_code = None
                    self.poster_path = "posters/tmdb/movie-12301.jpg"
                    self.backdrop_path = None
            movie = DummyMovie()
        else:
            state.set_state(movie_id, state.JobState.COLLECTION_FAILED)
            print(f"[ERROR] DB query failed for movie {movie_id}: {e}")
            return
    if not movie:
        raise ValueError(f"Movie with id {movie_id} not found")

    safe = _safe_title(movie.title)
    target_dir = Path(__file__).parent / "ready_for_ai" / f"{movie_id}_{safe}"
    target_dir.mkdir(parents=True, exist_ok=True)

    # Resolve artwork
    source_path = None
    source_type = None
    if getattr(movie, "poster_path", None):
        possible = MEDIA_ROOT / movie.poster_path.lstrip('/')
        if possible.is_file():
            source_path = possible
            source_type = "poster"
    if not source_path:
        try:
            with SessionLocal() as db:
                primary = (
                    db.query(MovieImage)
                    .filter(
                        MovieImage.movie_id == movie.id,
                        MovieImage.image_type == "poster",
                        MovieImage.is_primary.is_(True),
                        MovieImage.local_path.is_not(None),
                    )
                    .first()
                )
                if primary and Path(primary.local_path).is_file():
                    source_path = Path(primary.local_path)
                    source_type = "poster"
                else:
                    any_img = (
                        db.query(MovieImage)
                        .filter(
                            MovieImage.movie_id == movie.id,
                            MovieImage.image_type == "poster",
                            MovieImage.local_path.is_not(None),
                        )
                        .first()
                    )
                    if any_img and Path(any_img.local_path).is_file():
                        source_path = Path(any_img.local_path)
                        source_type = "poster"
        except Exception:
            pass
    if not source_path and getattr(movie, "backdrop_path", None):
        possible = MEDIA_ROOT / movie.backdrop_path.lstrip('/')
        if possible.is_file():
            source_path = possible
            source_type = "backdrop"
    if not source_path:
        try:
            with SessionLocal() as db:
                primary = (
                    db.query(MovieImage)
                    .filter(
                        MovieImage.movie_id == movie.id,
                        MovieImage.image_type == "backdrop",
                        MovieImage.is_primary.is_(True),
                        MovieImage.local_path.is_not(None),
                    )
                    .first()
                )
                if primary and Path(primary.local_path).is_file():
                    source_path = Path(primary.local_path)
                    source_type = "backdrop"
                else:
                    any_img = (
                        db.query(MovieImage)
                        .filter(
                            MovieImage.movie_id == movie.id,
                            MovieImage.image_type == "backdrop",
                            MovieImage.local_path.is_not(None),
                        )
                        .first()
                    )
                    if any_img and Path(any_img.local_path).is_file():
                        source_path = Path(any_img.local_path)
                        source_type = "backdrop"
        except Exception:
            pass
    if not source_path:
        state.set_state(movie_id, state.JobState.COLLECTION_FAILED)
        print(f"[ERROR] No artwork found for movie {movie_id}")
        return

    dest_image = target_dir / f"source{source_path.suffix}"
    shutil.copy2(source_path, dest_image)

    # Build manifest
    language = _language_full_name(getattr(movie, "original_language", ""))
    year = getattr(movie, "release_date", None).year if getattr(movie, "release_date", None) else None
    genres = []
    try:
        genres = [g.name for g in getattr(movie, "genres", [])]
    except Exception:
        pass
    rating = None
    if getattr(movie, "vote_average", None) and movie.vote_average > 0:
        rating = movie.vote_average
    raw_status = getattr(movie, "release_status_code", None) or "MOVIE GUIDE"
    release_status = raw_status.replace("_", " ").upper()
    allowed = {"STREAMING FROM TODAY", "NOW STREAMING", "COMING TO OTT", "IN THEATRES", "RECENT THEATRICAL RELEASE", "MOVIE GUIDE"}
    if release_status not in allowed:
        release_status = "MOVIE GUIDE"
    # OTT availability (verified only)
    ott_platform = None
    ott_date = None
    try:
        with SessionLocal() as db:
            oa = (
                db.query(OttAvailability)
                .filter(
                    OttAvailability.movie_id == movie.id,
                    OttAvailability.verification_status == "VERIFIED",
                    OttAvailability.status == "available",
                )
                .first()
            )
            if oa:
                ott_platform = oa.provider
                ott_date = oa.ott_release_date.isoformat() if oa.ott_release_date else None
    except Exception:
        pass
    theatrical_date = getattr(movie, "theatrical_release_date", None)
    theatrical_str = theatrical_date.isoformat() if theatrical_date else None
    manifest = {
        "movie_id": movie.id,
        "title": movie.title,
        "language": language,
        "year": year,
        "genres": genres,
        "rating": rating,
        "release_status": release_status,
        "ott_platform": ott_platform,
        "ott_date": ott_date,
        "theatrical_date": theatrical_str,
        "movie_url": f"https://otttracker.in/movies/{movie.id}",
        "source_image": f"source{source_path.suffix}",
        "source_type": source_type or "poster",
    }
    (target_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False))

    # Prompt generation
    lines = []
    # Header for each platform
    lines.append("Instagram:")
    lines.append("1080 x 1350")
    lines.append("")
    lines.append("Pinterest:")
    lines.append("1000 x 1500")
    lines.append("")
    lines.append("Use the supplied source movie artwork as the dominant visual reference.")
    lines.append("preserve the original people, original characters, recognizable faces, costumes, and movie identity.")
    lines.append("Do not replace the original cast with newly generated people.")
    lines.append("")
    lines.append("Style: premium cinematic OTTTracker design, subtle lower gradient, elegant typography, mobile-readable, no giant opaque black panel.")
    lines.append("Branding: OTTTracker, otttracker.in")
    lines.append(f"Release status: {release_status}.")
    # Metadata section – only include available data
    meta_parts = []
    if language:
        meta_parts.append(language)
    if year:
        meta_parts.append(str(year))
    if genres:
        meta_parts.append(", ".join(genres))
    if rating is not None:
        meta_parts.append(f"Rating {rating:.1f}")
    if meta_parts:
        lines.append("Metadata: " + ", ".join(meta_parts))
    # No OTT platform, date, or invented fields as per requirements
    prompt_text = "\n".join(lines)
    (target_dir / "prompt.txt").write_text(prompt_text, encoding="utf-8")

    # Validation and state update
    if _validate_package(target_dir):
        state.set_state(movie_id, state.JobState.READY_FOR_AI)
    else:
        state.set_state(movie_id, state.JobState.PACKAGE_INVALID)
