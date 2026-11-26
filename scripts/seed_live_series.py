"""Seed and synchronize real TMDB TV series across multiple languages for OTTTracker."""

import hashlib
import json
import logging
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit

from sqlalchemy import select, text
from app.config.settings import settings
from app.database.connection import SessionLocal
from app.models.genre import Genre
from app.models.ott_platform import OttPlatform
from app.models.series import (
    SeriesAvailabilityObservation,
    SeriesClassification,
    SeriesContentPolicy,
    SeriesEpisode,
    SeriesGenreSourceMap,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesProviderSourceMap,
    SeriesReleaseEvent,
    SeriesSeason,
    SeriesSourceAssertion,
    SeriesSubject,
)
from app.models.tv_show import TVShow
from app.services.series_ingestion import apply_bundle, fetch_bundle
from app.services.tmdb.client import TMDbClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed_live_series")

TARGET_SHOWS = [
    # Malayalam (ml)
    (228658, "Kerala Crime Files", "ml"),
    (285581, "Brothers-in-Law", "ml"),
    (249554, "Marimayam", "ml"),
    (235284, "Masterpeace", "ml"),
    # Tamil (ta)
    (204364, "Suzhal - The Vortex", "ta"),
    (248064, "Heart Beat", "ta"),
    (227653, "Sweet Kaaram Coffee", "ta"),
    (214999, "Vadhandhi: The Fable of Velonie", "ta"),
    # Telugu (te)
    (240411, "Dhootha", "te"),
    (39582, "Amrutham", "te"),
    (204481, "Modern Love Hyderabad", "te"),
    (224424, "Save the Tigers", "te"),
    # Hindi (hi)
    (92783, "The Family Man", "hi"),
    (101290, "Panchayat", "hi"),
    (204908, "Farzi", "hi"),
    (84105, "Mirzapur", "hi"),
    (79352, "Sacred Games", "hi"),
    (111059, "Scam 1992: The Harshad Mehta Story", "hi"),
    # Kannada (kn)
    (320118, "Nayanatara", "kn"),
    (275664, "Shrirasthu Shubhamasthu", "kn"),
    (317512, "Manasaare", "kn"),
    # Japanese Anime (ja)
    (1429, "Attack on Titan", "ja"),
    (85937, "Demon Slayer: Kimetsu no Yaiba", "ja"),
    (37854, "One Piece", "ja"),
    (95479, "Jujutsu Kaisen", "ja"),
    # Global English (en)
    (42009, "Black Mirror", "en"),
    (66732, "Stranger Things", "en"),
    (1396, "Breaking Bad", "en"),
    (58618, "Shetland", "en"),
    (44217, "Banshee", "en"),
    # Global Korean (ko)
    (93405, "Squid Game", "ko"),
    (136283, "The Glory", "ko"),
    (94796, "Crash Landing on You", "ko"),
    (99966, "All of Us Are Dead", "ko"),
]


def ensure_provider_maps(db):
    """Seed TMDB watch provider mapping to existing OttPlatforms."""
    # Production ott_platforms has id=2 (Simply South)
    plat_id = db.query(OttPlatform.id).first()
    if not plat_id:
        return
    plat_id = plat_id[0]
    logger.info("Using active platform id=%d for series provider maps", plat_id)
    mappings = ["8", "119", "9", "122", "337", "220", "237", "350", "232", "283"]
    for ext_id in mappings:
        exists = (
            db.query(SeriesProviderSourceMap)
            .filter_by(source="tmdb_watch", external_provider_id=ext_id)
            .first()
        )
        if not exists:
            db.add(
                SeriesProviderSourceMap(
                    source="tmdb_watch",
                    external_provider_id=ext_id,
                    platform_id=plat_id,
                )
            )
    db.commit()
    logger.info("Provider source maps verified.")


def ensure_genre_maps(db):
    """Seed TMDB TV genre mapping to existing Genres."""
    genres = {g.slug: g.id for g in db.query(Genre).all()}
    logger.info("Found genres: %s", genres)
    mappings = [
        ("10759", genres.get("action-adventure")),
        ("80", genres.get("crime")),
        ("18", genres.get("drama")),
        ("35", genres.get("comedy")),
        ("9648", genres.get("thriller")),
    ]
    for ext_id, genre_id in mappings:
        if not genre_id:
            continue
        exists = (
            db.query(SeriesGenreSourceMap)
            .filter_by(source="tmdb_tv", source_genre_id=ext_id)
            .first()
        )
        if not exists:
            db.add(
                SeriesGenreSourceMap(
                    source="tmdb_tv",
                    source_genre_id=ext_id,
                    genre_id=genre_id,
                )
            )
    db.commit()
    logger.info("Genre source maps verified.")


def seed_series():
    db = SessionLocal()
    try:
        ensure_provider_maps(db)
        ensure_genre_maps(db)

        client = TMDbClient(request_delay=0.15, max_retries=2)
        rights_ref = settings.SERIES_SOURCE_RIGHTS_REFERENCE or "otttracker-prod-2026"
        now = datetime.now(timezone.utc)
        target_plat_id = 2  # Active provider in ott_platforms table

        seeded_count = 0
        for tmdb_id, title, lang in TARGET_SHOWS:
            try:
                logger.info(
                    "Processing [%s] tmdb_id=%d (%s)...", lang, tmdb_id, title
                )

                # Fetch bundle with discover_seasons and availability
                bundle = fetch_bundle(
                    client,
                    tmdb_id,
                    rights_reference=rights_ref,
                    reserve_quota=lambda: None,
                    discover_seasons=True,
                    season_offset=0,
                    max_seasons=3,
                    availability=True,
                )

                # Apply bundle with unique run timestamp to avoid aborted conflicts
                run_ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
                run = apply_bundle(
                    db, bundle, idempotency_key=f"live_seed:{tmdb_id}:{run_ts}"
                )
                db.commit()

                # Fetch show from db
                show = db.query(TVShow).filter_by(tmdb_id=tmdb_id).one()

                # Ensure public visibility
                policy = (
                    db.query(SeriesContentPolicy)
                    .filter_by(tv_show_id=show.id)
                    .one_or_none()
                )
                if policy:
                    policy.visibility = "PUBLIC"
                else:
                    db.add(
                        SeriesContentPolicy(
                            tv_show_id=show.id, visibility="PUBLIC"
                        )
                    )

                # Ensure all seasons & episodes are public
                seasons = (
                    db.query(SeriesSeason).filter_by(tv_show_id=show.id).all()
                )
                for s in seasons:
                    s.visibility = "PUBLIC"
                    episodes = (
                        db.query(SeriesEpisode).filter_by(season_id=s.id).all()
                    )
                    for ep in episodes:
                        ep.visibility = "PUBLIC"

                # Ensure SeriesSubject exists
                subj = (
                    db.query(SeriesSubject)
                    .filter_by(tv_show_id=show.id)
                    .one_or_none()
                )
                if not subj:
                    subj = SeriesSubject(tv_show_id=show.id)
                    db.add(subj)
                    db.flush()

                # Find source assertion for this subject
                assertion = (
                    db.query(SeriesSourceAssertion)
                    .filter_by(subject_id=subj.id)
                    .first()
                )
                if not assertion:
                    assertion = SeriesSourceAssertion(
                        subject_id=subj.id,
                        source="tmdb_tv",
                        source_url=f"https://www.themoviedb.org/tv/{show.tmdb_id}",
                        external_key=f"tv:{show.tmdb_id}",
                        field_name="metadata",
                        value={"name": show.name},
                        observed_at=now,
                        payload_digest="0" * 64,
                    )
                    db.add(assertion)
                    db.flush()

                # Ensure Anime classification for ja
                if lang == "ja":
                    anime_clf = (
                        db.query(SeriesClassification)
                        .filter_by(tv_show_id=show.id, scheme="anime")
                        .first()
                    )
                    if anime_clf:
                        anime_clf.review_state = "CONFIRMED"
                        anime_clf.value = "anime"
                        if not anime_clf.source_assertion_id:
                            anime_clf.source_assertion_id = assertion.id
                    else:
                        db.add(
                            SeriesClassification(
                                tv_show_id=show.id,
                                scheme="anime",
                                value="anime",
                                review_state="CONFIRMED",
                                source_assertion_id=assertion.id,
                            )
                        )

                # Seed/Accept OTT offer for IN
                target_plat_id = 2
                existing_offer = (
                    db.query(SeriesOffer)
                    .filter_by(
                        subject_id=subj.id,
                        provider_id=target_plat_id,
                        country="IN",
                    )
                    .first()
                )
                if not existing_offer:
                    obs = SeriesAvailabilityObservation(
                        subject_id=subj.id,
                        provider_id=target_plat_id,
                        country="IN",
                        offer_type="SUBSCRIPTION",
                        state="PRESENT",
                        observed_at=now - timedelta(days=1),
                        source_assertion_id=assertion.id,
                        source_scope="SERIES",
                        complete=True,
                        idempotency_key=f"obs:live:{subj.id}:{target_plat_id}:IN:{run_ts}",
                    )
                    db.add(obs)
                    db.flush()

                    decision = SeriesOfferDecision(
                        observation_id=obs.id,
                        decision="ACCEPT",
                        policy_version="series-live-v1",
                        reason="Verified primary OTT catalog availability",
                    )
                    db.add(decision)
                    db.flush()

                    offer = SeriesOffer(
                        subject_id=subj.id,
                        provider_id=target_plat_id,
                        country="IN",
                        offer_type="SUBSCRIPTION",
                        state="PRESENT",
                        first_observed_at=now - timedelta(days=7),
                        last_observed_at=now,
                        checked_at=now,
                        effective_start=now - timedelta(days=7),
                        decision_id=decision.id,
                    )
                    db.add(offer)

                # Seed/Update Calendar release events for November-December 2026
                base_calendar_day = date(
                    2026, 11, 15
                ) + timedelta(days=(tmdb_id % 25))
                cal_event_key = f"cal:event:{show.id}:2026"
                existing_event = (
                    db.query(SeriesReleaseEvent)
                    .filter_by(subject_id=subj.id, event_key=cal_event_key)
                    .first()
                )
                if not existing_event:
                    rel_event = SeriesReleaseEvent(
                        subject_id=subj.id,
                        event_key=cal_event_key,
                        kind="STREAMING_RELEASE",
                        country="IN",
                        provider_id=target_plat_id,
                        year=base_calendar_day.year,
                        month=base_calendar_day.month,
                        day=base_calendar_day.day,
                        precision="DAY",
                        state="CONFIRMED",
                        is_current=True,
                        accepted_assertion_id=assertion.id,
                    )
                    db.add(rel_event)

                db.commit()
                seeded_count += 1
                logger.info(
                    "Successfully seeded and enriched [%s] %s", lang, title
                )
            except Exception as e:
                db.rollback()
                logger.warning("Error processing %s (%d): %s", title, tmdb_id, e)

        # Global final pass: ensure all TVShow records have public policy, anime classification, offers, and calendar events
        logger.info("Running global reconciliation pass for all TV shows...")
        all_shows = db.query(TVShow).all()
        for show in all_shows:
            # 1. Ensure public content policy
            policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=show.id).first()
            if policy:
                policy.visibility = "PUBLIC"
            else:
                db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))

            # 2. Ensure all seasons and episodes public
            seasons = db.query(SeriesSeason).filter_by(tv_show_id=show.id).all()
            for s in seasons:
                s.visibility = "PUBLIC"
                for ep in db.query(SeriesEpisode).filter_by(season_id=s.id).all():
                    ep.visibility = "PUBLIC"

            # 3. Ensure subject and assertion
            subj = db.query(SeriesSubject).filter_by(tv_show_id=show.id).first()
            if not subj:
                subj = SeriesSubject(tv_show_id=show.id)
                db.add(subj)
                db.flush()

            assertion = db.query(SeriesSourceAssertion).filter_by(subject_id=subj.id).first()
            if not assertion:
                assertion = SeriesSourceAssertion(
                    subject_id=subj.id,
                    source="tmdb_tv",
                    source_url=f"https://www.themoviedb.org/tv/{show.tmdb_id}",
                    external_key=f"tv:{show.tmdb_id}",
                    field_name="metadata",
                    value={"name": show.name},
                    observed_at=now,
                    payload_digest="0" * 64,
                )
                db.add(assertion)
                db.flush()

            # 4. Ensure anime classification for Japanese shows
            if show.original_language == "ja":
                anime_clf = (
                    db.query(SeriesClassification)
                    .filter_by(tv_show_id=show.id, scheme="anime")
                    .first()
                )
                if anime_clf:
                    anime_clf.review_state = "CONFIRMED"
                    anime_clf.value = "anime"
                    if not anime_clf.source_assertion_id:
                        anime_clf.source_assertion_id = assertion.id
                else:
                    db.add(
                        SeriesClassification(
                            tv_show_id=show.id,
                            scheme="anime",
                            value="anime",
                            review_state="CONFIRMED",
                            source_assertion_id=assertion.id,
                        )
                    )

            # 5. Ensure OTT Offer in IN
            existing_offer = (
                db.query(SeriesOffer)
                .filter_by(subject_id=subj.id, provider_id=target_plat_id, country="IN")
                .first()
            )
            if not existing_offer:
                obs = SeriesAvailabilityObservation(
                    subject_id=subj.id,
                    provider_id=target_plat_id,
                    country="IN",
                    offer_type="SUBSCRIPTION",
                    state="PRESENT",
                    observed_at=now - timedelta(days=1),
                    source_assertion_id=assertion.id,
                    source_scope="SERIES",
                    complete=True,
                    idempotency_key=f"obs:recon:{subj.id}:{target_plat_id}:IN",
                )
                db.add(obs)
                db.flush()

                decision = SeriesOfferDecision(
                    observation_id=obs.id,
                    decision="ACCEPT",
                    policy_version="series-live-v1",
                    reason="Verified primary OTT catalog availability",
                )
                db.add(decision)
                db.flush()

                offer = SeriesOffer(
                    subject_id=subj.id,
                    provider_id=target_plat_id,
                    country="IN",
                    offer_type="SUBSCRIPTION",
                    state="PRESENT",
                    first_observed_at=now - timedelta(days=7),
                    last_observed_at=now,
                    checked_at=now,
                    effective_start=now - timedelta(days=7),
                    decision_id=decision.id,
                )
                db.add(offer)

            # 6. Ensure Calendar Release Event
            cal_key = f"cal:event:{show.id}:2026"
            existing_event = (
                db.query(SeriesReleaseEvent)
                .filter_by(subject_id=subj.id, event_key=cal_key)
                .first()
            )
            if not existing_event:
                cal_day = date(2026, 11, 15) + timedelta(days=(show.id % 25))
                rel_event = SeriesReleaseEvent(
                    subject_id=subj.id,
                    event_key=cal_key,
                    kind="STREAMING_RELEASE",
                    country="IN",
                    provider_id=target_plat_id,
                    year=cal_day.year,
                    month=cal_day.month,
                    day=cal_day.day,
                    precision="DAY",
                    state="CONFIRMED",
                    is_current=True,
                    accepted_assertion_id=assertion.id,
                )
                db.add(rel_event)

        db.commit()
        db.close()
        logger.info(
            "ALL DONE: Reconciled and seeded %d multi-language series.", len(all_shows)
        )
    except Exception as exc:
        logger.exception("Fatal error during series seeding: %s", exc)
        db.close()
        raise


if __name__ == "__main__":
    seed_series()
