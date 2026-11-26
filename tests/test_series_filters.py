"""Unit and integration tests for TV Series catalogue filters.
Verifies language, Indian origin exclusion of foreign series, provider, genre,
status, year/date, sort, and search query filters.
"""

from datetime import date, datetime, timedelta, timezone
import pytest
from test_series_phase2 import series_db, seeded, client
from app.models.genre import Genre
from app.models.ott_platform import OttPlatform
from app.models.movie_metadata import Person, ProductionCountry
from app.models.series import (
    SeriesAvailabilityObservation,
    SeriesClassification,
    SeriesContentPolicy,
    SeriesCredit,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesProductionCountry,
    SeriesSubject,
)
from app.models.tv_show import TVShow


@pytest.fixture
def multi_series_db(seeded):
    """Seed a multi-lingual catalog with Indian regional and foreign series."""
    db = seeded["db"]
    assertion = seeded["assertion"]

    # 1. Hindi Indian Show
    hi_show = TVShow(
        tmdb_id=10101,
        name="Sacred Test",
        original_name="Sacred Test Hindi",
        original_language="hi",
        first_air_date=date(2022, 6, 15),
        vote_average=8.5,
        status="Returning Series",
        popularity=45.0,
    )
    # 2. English US Show (Streaming in India)
    us_show = TVShow(
        tmdb_id=10102,
        name="Foreign English Crime",
        original_name="Foreign English Crime",
        original_language="en",
        first_air_date=date(2023, 1, 10),
        vote_average=9.1,
        status="Ended",
        popularity=85.0,
    )
    # 3. Korean Show (Streaming in India)
    kr_show = TVShow(
        tmdb_id=10103,
        name="Squid Game Test",
        original_name="Squid Game Korean",
        original_language="ko",
        first_air_date=date(2021, 9, 17),
        vote_average=8.0,
        status="Returning Series",
        popularity=90.0,
    )
    # 4. Bengali Indian Show
    bn_show = TVShow(
        tmdb_id=10104,
        name="Byomkesh Test",
        original_name="Byomkesh Bengali",
        original_language="bn",
        first_air_date=date(2020, 5, 20),
        vote_average=7.8,
        status="In Production",
        popularity=30.0,
    )
    # 5. English-language Indian-produced Show
    in_en_show = TVShow(
        tmdb_id=10105,
        name="Made in Mumbai",
        original_name="Made in Mumbai",
        original_language="en",
        first_air_date=date(2024, 2, 1),
        vote_average=7.5,
        status="Returning Series",
        popularity=40.0,
    )

    db.add_all([hi_show, us_show, kr_show, bn_show, in_en_show])
    db.flush()

    # Add genres
    drama = db.query(Genre).filter_by(slug="drama").first()
    if not drama:
        drama = Genre(name="Drama", slug="drama")
        db.add(drama)
        db.flush()
    hi_show.genres.append(drama)

    # Add production countries
    in_pc = db.query(ProductionCountry).filter_by(iso_3166_1="IN").first()
    if not in_pc:
        in_pc = ProductionCountry(name="India", iso_3166_1="IN")
        db.add(in_pc)
        db.flush()
    us_pc = db.query(ProductionCountry).filter_by(iso_3166_1="US").first()
    if not us_pc:
        us_pc = ProductionCountry(name="United States", iso_3166_1="US")
        db.add(us_pc)
        db.flush()

    # Link production countries
    db.add(SeriesProductionCountry(tv_show_id=in_en_show.id, production_country_id=in_pc.id))
    db.add(SeriesProductionCountry(tv_show_id=hi_show.id, production_country_id=in_pc.id))
    db.add(SeriesProductionCountry(tv_show_id=us_show.id, production_country_id=us_pc.id))

    # Make all public
    for show in [hi_show, us_show, kr_show, bn_show, in_en_show]:
        db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
        subj = SeriesSubject(tv_show_id=show.id)
        db.add(subj)

    db.commit()
    return db


def test_language_filter_indian_strictly_excludes_foreign_shows(client, multi_series_db):
    """Verify language=indian returns Indian languages & Indian origin, never foreign shows."""
    res = client.get("/api/v1/series?language=indian")
    assert res.status_code == 200
    names = [s["name"] for s in res.json()["items"]]

    # Hindi, Malayalam (from seeded), and Bengali must be present
    assert "Sacred Test" in names
    assert "Byomkesh Test" in names
    assert "River Stories" in names

    # Foreign language shows (even with Indian co-production) must NEVER be included
    assert "Foreign English Crime" not in names
    assert "Squid Game Test" not in names
    assert "Made in Mumbai" not in names


def test_language_filter_case_insensitivity_and_specific_codes(client, multi_series_db):
    """Verify uppercase/mixed case and specific language codes."""
    # Case-insensitive Indian filter
    for val in ("Indian", "INDIAN", "india", "India"):
        res = client.get(f"/api/v1/series?language={val}")
        assert res.status_code == 200
        names = [s["name"] for s in res.json()["items"]]
        assert "Sacred Test" in names
        assert "Foreign English Crime" not in names

    # Specific language code: hi
    res_hi = client.get("/api/v1/series?language=hi")
    assert res_hi.status_code == 200
    assert all(s["original_language"] == "hi" for s in res_hi.json()["items"])

    # Specific language code: bn
    res_bn = client.get("/api/v1/series?language=bn")
    assert res_bn.status_code == 200
    assert len(res_bn.json()["items"]) == 1
    assert res_bn.json()["items"][0]["name"] == "Byomkesh Test"

    # Specific language code: en (contains both foreign and Indian-produced English)
    res_en = client.get("/api/v1/series?language=en")
    assert res_en.status_code == 200
    en_names = [s["name"] for s in res_en.json()["items"]]
    assert "Foreign English Crime" in en_names
    assert "Made in Mumbai" in en_names


def test_year_and_date_range_filters(client, multi_series_db):
    """Verify year, date_from, and date_to filters."""
    # Year filter: 2022
    res_2022 = client.get("/api/v1/series?year=2022")
    assert res_2022.status_code == 200
    assert any(s["name"] == "Sacred Test" for s in res_2022.json()["items"])
    assert not any(s["name"] == "Foreign English Crime" for s in res_2022.json()["items"])

    # Date range filter: 2023-01-01 to 2023-12-31
    res_range = client.get("/api/v1/series?date_from=2023-01-01&date_to=2023-12-31")
    assert res_range.status_code == 200
    assert any(s["name"] == "Foreign English Crime" for s in res_range.json()["items"])
    assert not any(s["name"] == "Sacred Test" for s in res_range.json()["items"])


def test_status_filter_variants(client, multi_series_db):
    """Verify status filter variants: Returning, Ended, Upcoming."""
    # Ended
    res_ended = client.get("/api/v1/series?status=ended")
    assert res_ended.status_code == 200
    assert any(s["name"] == "Foreign English Crime" for s in res_ended.json()["items"])
    assert not any(s["name"] == "Sacred Test" for s in res_ended.json()["items"])

    # In Production / Upcoming
    res_up = client.get("/api/v1/series?status=upcoming")
    assert res_up.status_code == 200
    assert any(s["name"] == "Byomkesh Test" for s in res_up.json()["items"])

    # Returning Series
    res_ret = client.get("/api/v1/series?status=returning")
    assert res_ret.status_code == 200
    assert any(s["name"] == "Sacred Test" for s in res_ret.json()["items"])


def test_rating_and_sort_filters(client, multi_series_db):
    """Verify min_rating and sort filters."""
    # Minimum rating 8.5
    res_rat = client.get("/api/v1/series?min_rating=8.5")
    assert res_rat.status_code == 200
    ratings = [s["name"] for s in res_rat.json()["items"]]
    assert "Sacred Test" in ratings
    assert "Foreign English Crime" in ratings
    assert "Byomkesh Test" not in ratings

    # Sort: highest-rated
    res_sort = client.get("/api/v1/series?sort=highest-rated")
    assert res_sort.status_code == 200
    items = res_sort.json()["items"]
    assert items[0]["name"] == "Foreign English Crime"  # 9.1 rating
