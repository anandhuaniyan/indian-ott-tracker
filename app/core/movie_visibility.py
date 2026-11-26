"""Fail-closed movie access using the existing content-safety policy."""
from fastapi import HTTPException
from app.models.movie import Movie
from app.services.content_safety import VISIBILITY

PUBLIC_MOVIE_VISIBILITIES = tuple(sorted(set(VISIBILITY.values()) - {"HIDDEN"}))


def public_movie_condition():
    # Unknown/internal values must never acquire public access by exclusion.
    return Movie.safety_public_visibility.in_(PUBLIC_MOVIE_VISIBILITIES)


def require_public_movie(db, movie_id):
    if not db.query(Movie.id).filter(Movie.id == movie_id, public_movie_condition()).with_for_update(read=True).first():
        raise HTTPException(404, "Movie not found")
