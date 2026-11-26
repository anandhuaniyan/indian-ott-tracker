"""Unit tests for TV series & Anime social publishing pipeline."""

from datetime import date, datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.base import Base
from app.models.genre import Genre, tv_show_genres
from app.models.instagram import InstagramPost
from app.models.ott_platform import OttPlatform
from app.models.pinterest import PinterestPin
from app.models.series import (
    SeriesClassification,
    SeriesContentPolicy,
    SeriesOffer,
    SeriesSubject,
)
from app.models.series_social import SeriesSocialPost
from app.models.tv_show import TVShow
from app.services.series_social import (
    ensure_series_social_tables,
    format_series_caption,
    format_series_pin,
    get_series_hashtags,
    get_shared_daily_social_allowance,
    select_series_social_candidates,
)


@pytest.fixture
def test_db():
    """In-memory SQLite session with social and series tables."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(
        bind=engine,
        tables=[
            TVShow.__table__,
            Genre.__table__,
            tv_show_genres,
            OttPlatform.__table__,
            SeriesSubject.__table__,
            SeriesContentPolicy.__table__,
            SeriesOffer.__table__,
            SeriesClassification.__table__,
            PinterestPin.__table__,
            InstagramPost.__table__,
            SeriesSocialPost.__table__,
        ],
    )
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()


def test_format_series_caption_contains_canonical_link_and_hashtags():
    show = TVShow(
        id=101,
        tmdb_id=55555,
        name="Kerala Crime Files",
        original_language="ml",
        first_air_date=date(2023, 6, 23),
        number_of_seasons=1,
        number_of_episodes=6,
        overview="Police officers investigate a mysterious murder in a suburban lodge.",
    )

    caption = format_series_caption(
        show,
        ott_platform="JioHotstar",
        canonical_base="https://otttracker.in",
        is_anime=False,
    )

    assert "Kerala Crime Files" in caption
    assert "JioHotstar" in caption
    assert "https://otttracker.in/series/101" in caption
    assert "#MalayalamSeries" in caption
    assert "#JioHotstar" in caption
    assert "#IndianOTT" in caption
    assert "#OTTTracker" in caption


def test_format_series_pin_contains_metadata_and_board():
    show = TVShow(
        id=202,
        tmdb_id=66666,
        name="Attack on Titan",
        original_language="ja",
        first_air_date=date(2013, 4, 7),
        number_of_seasons=4,
        number_of_episodes=87,
    )

    pin = format_series_pin(
        show,
        ott_platform="Netflix",
        canonical_base="https://otttracker.in",
        is_anime=True,
    )

    assert "Attack on Titan" in pin["pin_title"]
    assert "Watch Anime on Netflix" in pin["pin_title"]
    assert "https://otttracker.in/series/202" == pin["destination_url"]
    assert "International Cinema & Anime" == pin["board_name"]
    assert "Stream Attack on Titan in Japanese on Netflix" in pin["pin_description"]


def test_shared_daily_social_allowance_respects_caps(test_db):
    now = datetime.now(timezone.utc)

    # 1. Initially 0 published
    allowance = get_shared_daily_social_allowance(test_db, platform="pinterest", daily_cap=15)
    assert allowance["total_published_today"] == 0
    assert allowance["remaining_allowance"] == 15

    # 2. Simulate 5 movie pins published today
    for i in range(5):
        test_db.add(
            PinterestPin(
                movie_id=1000 + i,
                pin_type="NOW_STREAMING",
                template="NOW_STREAMING",
                pin_title=f"Movie {i}",
                pin_description=f"Desc {i}",
                destination_url=f"https://otttracker.in/movies/{1000 + i}",
                status="PUBLISHED",
                published_at=now,
                api_environment="production",
            )
        )

    # 3. Simulate 3 series posts published today
    for i in range(3):
        test_db.add(
            SeriesSocialPost(
                tv_show_id=2000 + i,
                platform="pinterest",
                status="PUBLISHED",
                published_at=now,
            )
        )
    test_db.commit()

    allowance = get_shared_daily_social_allowance(test_db, platform="pinterest", daily_cap=15)
    assert allowance["movie_published_today"] == 5
    assert allowance["series_published_today"] == 3
    assert allowance["total_published_today"] == 8
    assert allowance["remaining_allowance"] == 7

    # 4. When total reaches daily cap
    for i in range(7):
        test_db.add(
            SeriesSocialPost(
                tv_show_id=3000 + i,
                platform="pinterest",
                status="PUBLISHED",
                published_at=now,
            )
        )
    test_db.commit()

    allowance = get_shared_daily_social_allowance(test_db, platform="pinterest", daily_cap=15)
    assert allowance["total_published_today"] == 15
    assert allowance["remaining_allowance"] == 0


def test_select_series_social_candidates_prioritization_and_deduplication(test_db):
    now = datetime.now(timezone.utc)

    # Create OTT Platform
    plat = OttPlatform(id=1, name="Prime Video", slug="prime-video", is_active=True)
    test_db.add(plat)

    # Create sample shows:
    # Show 1: Malayalam (Regional Indian - Tier 1)
    s_ml = TVShow(
        id=1,
        tmdb_id=101,
        name="Malayalam Thriller",
        original_language="ml",
        adult=False,
        poster_path="/ml.jpg",
        popularity=85.0,
    )
    # Show 2: Japanese Anime (Anime - Tier 2)
    s_ja = TVShow(
        id=2,
        tmdb_id=102,
        name="Anime Adventure",
        original_language="ja",
        adult=False,
        poster_path="/ja.jpg",
        popularity=95.0,
    )
    # Show 3: English (Global - Tier 3)
    s_en = TVShow(
        id=3,
        tmdb_id=103,
        name="English Drama",
        original_language="en",
        adult=False,
        poster_path="/en.jpg",
        popularity=70.0,
    )
    # Show 4: Ineligible Adult show
    s_adult = TVShow(
        id=4,
        tmdb_id=104,
        name="Adult Content",
        original_language="hi",
        adult=True,
        poster_path="/adult.jpg",
        popularity=99.0,
    )

    test_db.add_all([s_ml, s_ja, s_en, s_adult])
    test_db.flush()

    for idx, s in enumerate([s_ml, s_ja, s_en, s_adult], start=1):
        test_db.add(SeriesContentPolicy(tv_show_id=s.id, visibility="PUBLIC"))
        subj = SeriesSubject(id=s.id, tv_show_id=s.id)
        test_db.add(subj)
        test_db.flush()

        test_db.add(
            SeriesOffer(
                id=idx,
                subject_id=subj.id,
                provider_id=plat.id,
                country="IN",
                state="PRESENT",
                offer_type="SUBSCRIPTION",
                first_observed_at=now,
                last_observed_at=now,
                checked_at=now,
                decision_id=1,
            )
        )
    test_db.commit()

    # Select candidates
    candidates = select_series_social_candidates(
        test_db,
        platform="instagram",
        limit=5,
        enforce_daily_cap=False,
    )

    # Adult show must be excluded
    candidate_ids = [c["show_id"] for c in candidates]
    assert 4 not in candidate_ids

    # Priority order: Tier 1 (ml) -> Tier 2 (ja) -> Tier 3 (en)
    assert candidate_ids == [1, 2, 3]

    # Deduplication test: mark Show 1 as published
    test_db.add(
        SeriesSocialPost(
            tv_show_id=1,
            platform="instagram",
            status="PUBLISHED",
            published_at=now,
        )
    )
    test_db.commit()

    # Next candidate selection must exclude Show 1
    new_candidates = select_series_social_candidates(
        test_db,
        platform="instagram",
        limit=5,
        enforce_daily_cap=False,
    )
    new_candidate_ids = [c["show_id"] for c in new_candidates]
    assert 1 not in new_candidate_ids
    assert new_candidate_ids == [2, 3]
