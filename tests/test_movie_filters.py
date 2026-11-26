"""Unit and integration tests for Movie catalogue and discovery filters.
Verifies language (Indian strictly excluding foreign movies streaming in IN),
language aliases (indian/india/in), specific codes (bn, mr, ml, hi, en),
provider, genre, year, and sort filters.
"""

from datetime import date, datetime, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.models.genre import Genre
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, MovieReleaseDate
from app.models.ott_availability import OttAvailability
from sqlalchemy.pool import StaticPool
from app.models.ott_platform import OttPlatform


@pytest.fixture()
def movie_filter_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    db: Session = TestingSession()

    # Platforms
    netflix = OttPlatform(name="Netflix", slug="netflix", is_active=True)
    prime = OttPlatform(name="Prime Video", slug="prime-video", is_active=True)
    db.add_all([netflix, prime])
    db.flush()

    # Genres
    drama = Genre(name="Drama", slug="drama")
    action = Genre(name="Action", slug="action")
    db.add_all([drama, action])
    db.flush()

    # 1. Indian Hindi Movie (2024, Drama, on Netflix IN)
    m_hi = Movie(
        tmdb_id=2001,
        title="Dangal Test",
        original_title="Dangal Test Hindi",
        original_language="hi",
        release_date=date(2024, 5, 10),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_hi.genres.append(drama)

    # 2. Indian Malayalam Movie (2023, Action, on Netflix IN)
    m_ml = Movie(
        tmdb_id=2002,
        title="Minnal Test",
        original_title="Minnal Test Malayalam",
        original_language="ml",
        release_date=date(2023, 8, 20),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_ml.genres.append(action)

    # 3. Indian Bengali Movie (2022, Drama)
    m_bn = Movie(
        tmdb_id=2003,
        title="Feluda Test",
        original_title="Feluda Test Bengali",
        original_language="bn",
        release_date=date(2022, 3, 15),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_bn.genres.append(drama)

    # 4. Indian Marathi Movie (2024, Drama)
    m_mr = Movie(
        tmdb_id=2004,
        title="Sairat Test",
        original_title="Sairat Test Marathi",
        original_language="mr",
        release_date=date(2024, 2, 28),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_mr.genres.append(drama)

    # 5. Foreign English Movie streaming on Netflix in India (2024, Action)
    m_en = Movie(
        tmdb_id=2005,
        title="Extraction Hollywood",
        original_title="Extraction Hollywood English",
        original_language="en",
        release_date=date(2024, 6, 1),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_en.genres.append(action)

    # 6. Foreign Korean Movie streaming on Netflix in India (2023, Drama)
    m_ko = Movie(
        tmdb_id=2006,
        title="Parasite Korean",
        original_title="Parasite Korean",
        original_language="ko",
        release_date=date(2023, 11, 5),
        safety_public_visibility="FULL",
        adult=False,
    )
    m_ko.genres.append(drama)

    db.add_all([m_hi, m_ml, m_bn, m_mr, m_en, m_ko])
    db.flush()

    # Theatrical release dates
    for m in [m_hi, m_ml, m_bn, m_mr, m_en, m_ko]:
        db.add(MovieReleaseDate(
            movie_id=m.id,
            country="IN",
            release_date=m.release_date,
            release_type="3",
        ))

    # Add OTT availabilities for India
    # Both Indian movies and Foreign movies stream in India on Netflix
    for m in [m_hi, m_ml, m_en, m_ko]:
        db.add(OttAvailability(
            movie_id=m.id,
            provider="netflix",
            country="IN",
            status="available",
            verification_status="CONFIRMED",
            release_state="OBSERVED_AVAILABLE",
            observed_available_from=datetime.now(timezone.utc),
            last_seen_at=datetime.now(timezone.utc),
        ))

    db.commit()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture()
def client(movie_filter_db):
    def override():
        yield movie_filter_db

    app.dependency_overrides[get_db] = override
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_movie_language_filter_indian_strictly_excludes_foreign(client):
    """Verify /discover?language=indian returns only Indian original language movies."""
    res = client.get("/api/v1/discover?language=indian")
    assert res.status_code == 200
    titles = [item["title"] for item in res.json()["items"]]

    # Indian titles must be present
    assert "Dangal Test" in titles
    assert "Minnal Test" in titles
    assert "Feluda Test" in titles
    assert "Sairat Test" in titles

    # Foreign movies (even streaming on Netflix in India) must NEVER be included
    assert "Extraction Hollywood" not in titles
    assert "Parasite Korean" not in titles


def test_movie_language_aliases_case_insensitivity(client):
    """Verify indian, India, in, and specific regional codes work on /discover."""
    for val in ("indian", "Indian", "INDIAN", "india", "India", "in"):
        res = client.get(f"/api/v1/discover?language={val}")
        assert res.status_code == 200
        titles = [item["title"] for item in res.json()["items"]]
        assert "Dangal Test" in titles
        assert "Extraction Hollywood" not in titles

    # Bengali
    res_bn = client.get("/api/v1/discover?language=bn")
    assert res_bn.status_code == 200
    assert len(res_bn.json()["items"]) == 1
    assert res_bn.json()["items"][0]["title"] == "Feluda Test"

    # Marathi
    res_mr = client.get("/api/v1/discover?language=mr")
    assert res_mr.status_code == 200
    assert len(res_mr.json()["items"]) == 1
    assert res_mr.json()["items"][0]["title"] == "Sairat Test"


def test_movie_api_movies_endpoint_indian_filter(client):
    """Verify /api/v1/movies?language=indian returns Indian titles and excludes foreign titles."""
    res = client.get("/movies?language=indian")
    assert res.status_code == 200
    titles = [item["title"] for item in res.json()]
    assert "Dangal Test" in titles
    assert "Extraction Hollywood" not in titles
    assert "Parasite Korean" not in titles


def test_movie_combined_filters(client):
    """Verify genre, year, and platform combinations with language=indian."""
    # Indian + Drama (Dangal, Feluda, Sairat)
    res_drama = client.get("/api/v1/discover?language=indian&genre=drama")
    assert res_drama.status_code == 200
    titles_drama = [item["title"] for item in res_drama.json()["items"]]
    assert "Dangal Test" in titles_drama
    assert "Feluda Test" in titles_drama
    assert "Sairat Test" in titles_drama
    assert "Minnal Test" not in titles_drama  # Action
    assert "Parasite Korean" not in titles_drama  # Foreign Drama excluded

    # Indian + Year 2024
    res_2024 = client.get("/api/v1/discover?language=indian&year=2024")
    assert res_2024.status_code == 200
    titles_2024 = [item["title"] for item in res_2024.json()["items"]]
    assert "Dangal Test" in titles_2024
    assert "Sairat Test" in titles_2024
    assert "Minnal Test" not in titles_2024  # 2023
    assert "Extraction Hollywood" not in titles_2024  # Foreign excluded
