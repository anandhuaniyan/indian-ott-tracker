"""Additive series domain; no changes to movie ownership or legacy TV offers."""

from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import TimestampMixin
from app.models.tv_show import TVShow

ID = BigInteger().with_variant(Integer, "sqlite")
DATA = JSON().with_variant(JSONB(), "postgresql")


class SeriesRow(TimestampMixin):
    id: Mapped[int] = mapped_column(ID, primary_key=True)


class SeriesSeason(SeriesRow, Base):
    __tablename__ = "series_seasons"
    __table_args__ = (
        UniqueConstraint("tv_show_id", "season_number"),
        CheckConstraint("season_number >= 0"),
        CheckConstraint("episode_count IS NULL OR episode_count >= 0"),
    )
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), index=True
    )
    season_number: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(500))
    overview: Mapped[str | None] = mapped_column(Text)
    air_date: Mapped[date | None] = mapped_column(Date)
    poster_path: Mapped[str | None] = mapped_column(String(500))
    episode_count: Mapped[int | None] = mapped_column(Integer)
    ingestion_state: Mapped[str] = mapped_column(String(20), server_default="PARTIAL")
    visibility: Mapped[str] = mapped_column(String(20), server_default="DRAFT")
    tv_show: Mapped["TVShow"] = relationship()
    episodes: Mapped[list["SeriesEpisode"]] = relationship(
        back_populates="season", passive_deletes=True
    )


class SeriesEpisode(SeriesRow, Base):
    __tablename__ = "series_episodes"
    __table_args__ = (
        UniqueConstraint("season_id", "episode_number"),
        CheckConstraint("episode_number >= 0"),
        CheckConstraint("runtime_minutes IS NULL OR runtime_minutes > 0"),
    )
    season_id: Mapped[int] = mapped_column(
        ForeignKey("series_seasons.id", ondelete="RESTRICT"), index=True
    )
    episode_number: Mapped[int] = mapped_column(Integer)
    name: Mapped[str] = mapped_column(String(500))
    overview: Mapped[str | None] = mapped_column(Text)
    air_date: Mapped[date | None] = mapped_column(Date, index=True)
    runtime_minutes: Mapped[int | None] = mapped_column(Integer)
    visibility: Mapped[str] = mapped_column(String(20), server_default="DRAFT")
    season: Mapped[SeriesSeason] = relationship(back_populates="episodes")


class SeriesSubject(SeriesRow, Base):
    __tablename__ = "series_subjects"
    __table_args__ = (
        CheckConstraint(
            "(CASE WHEN tv_show_id IS NULL THEN 0 ELSE 1 END + CASE WHEN season_id IS NULL THEN 0 ELSE 1 END + CASE WHEN episode_id IS NULL THEN 0 ELSE 1 END) = 1",
            name="ck_series_subject_exactly_one",
        ),
    )
    tv_show_id: Mapped[int | None] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT")
    )
    season_id: Mapped[int | None] = mapped_column(
        ForeignKey("series_seasons.id", ondelete="RESTRICT")
    )
    episode_id: Mapped[int | None] = mapped_column(
        ForeignKey("series_episodes.id", ondelete="RESTRICT")
    )
    tv_show: Mapped["TVShow | None"] = relationship()
    season: Mapped["SeriesSeason | None"] = relationship()
    episode: Mapped["SeriesEpisode | None"] = relationship()


for _field in ("tv_show_id", "season_id", "episode_id"):
    Index(
        f"uq_series_subject_{_field}",
        getattr(SeriesSubject, _field),
        unique=True,
        postgresql_where=text(f"{_field} IS NOT NULL"),
        sqlite_where=text(f"{_field} IS NOT NULL"),
    )


class SeriesIngestRun(SeriesRow, Base):
    __tablename__ = "series_ingest_runs"
    source: Mapped[str] = mapped_column(String(50))
    job_kind: Mapped[str] = mapped_column(String(50))
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True)
    status: Mapped[str] = mapped_column(String(30), server_default="PENDING")
    checkpoint: Mapped[dict | None] = mapped_column(DATA)
    counters: Mapped[dict | None] = mapped_column(DATA)
    failure_code: Mapped[str | None] = mapped_column(String(60))


class SeriesSourceAssertion(SeriesRow, Base):
    __tablename__ = "series_source_assertions"
    __table_args__ = (CheckConstraint("confidence >= 0 AND confidence <= 100"),)
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    source: Mapped[str] = mapped_column(String(50))
    source_url: Mapped[str] = mapped_column(String(1000))
    external_key: Mapped[str] = mapped_column(String(255))
    field_name: Mapped[str] = mapped_column(String(60))
    value: Mapped[dict] = mapped_column(DATA)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    confidence: Mapped[int] = mapped_column(Integer, server_default="0")
    verification_state: Mapped[str] = mapped_column(
        String(30), server_default="UNVERIFIED"
    )
    ingest_run_id: Mapped[int | None] = mapped_column(
        ForeignKey("series_ingest_runs.id", ondelete="RESTRICT"), index=True
    )
    payload_digest: Mapped[str] = mapped_column(String(64))


class SeriesExternalId(SeriesRow, Base):
    __tablename__ = "series_external_ids"
    __table_args__ = (
        UniqueConstraint("provider", "external_id"),
        UniqueConstraint("subject_id", "provider"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    provider: Mapped[str] = mapped_column(String(50))
    external_id: Mapped[str] = mapped_column(String(255))
    source_url: Mapped[str | None] = mapped_column(String(1000))
    verification_state: Mapped[str] = mapped_column(
        String(30), server_default="UNVERIFIED"
    )


class SeriesContentPolicy(SeriesRow, Base):
    __tablename__ = "series_content_policy"
    __table_args__ = (
        CheckConstraint("visibility IN ('DRAFT','PUBLIC','RESTRICTED','HIDDEN')"),
    )
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), unique=True
    )
    visibility: Mapped[str] = mapped_column(String(20), server_default="DRAFT")
    classification_status: Mapped[str] = mapped_column(
        String(30), server_default="UNKNOWN"
    )
    reasons: Mapped[list | None] = mapped_column(DATA)


class SeriesClassification(SeriesRow, Base):
    __tablename__ = "series_classifications"
    __table_args__ = (
        CheckConstraint("scheme IN ('animation','anime','distribution')"),
        CheckConstraint(
            "review_state IN ('UNKNOWN','CANDIDATE','CONFIRMED','REJECTED')"
        ),
        CheckConstraint(
            "review_state <> 'CONFIRMED' OR source_assertion_id IS NOT NULL"
        ),
    )
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), index=True
    )
    scheme: Mapped[str] = mapped_column(String(30))
    value: Mapped[str] = mapped_column(String(60))
    review_state: Mapped[str] = mapped_column(String(20), server_default="UNKNOWN")
    source_assertion_id: Mapped[int | None] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )
    reviewer_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )


Index(
    "uq_series_confirmed_classification",
    SeriesClassification.tv_show_id,
    SeriesClassification.scheme,
    unique=True,
    postgresql_where=text("review_state = 'CONFIRMED' AND scheme <> 'distribution'"),
    sqlite_where=text("review_state = 'CONFIRMED' AND scheme <> 'distribution'"),
)


class SeriesLocalization(SeriesRow, Base):
    __tablename__ = "series_localizations"
    __table_args__ = (UniqueConstraint("subject_id", "language_tag"),)
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    language_tag: Mapped[str] = mapped_column(String(20))
    name: Mapped[str] = mapped_column(String(500))
    overview: Mapped[str | None] = mapped_column(Text)
    source_assertion_id: Mapped[int] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )


class SeriesAlias(SeriesRow, Base):
    __tablename__ = "series_aliases"
    __table_args__ = (UniqueConstraint("subject_id", "locale", "normalized_title"),)
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    locale: Mapped[str] = mapped_column(String(20), server_default="und")
    country: Mapped[str | None] = mapped_column(String(2))
    title: Mapped[str] = mapped_column(String(500))
    normalized_title: Mapped[str] = mapped_column(String(500), index=True)
    title_type: Mapped[str] = mapped_column(String(30), server_default="alternate")
    source_assertion_id: Mapped[int] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )


class SeriesCredit(SeriesRow, Base):
    __tablename__ = "series_credits"
    __table_args__ = (
        UniqueConstraint("subject_id", "source", "source_credit_id"),
        CheckConstraint("credit_type IN ('cast','crew')"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    person_id: Mapped[int] = mapped_column(
        ForeignKey("people.id", ondelete="RESTRICT"), index=True
    )
    source: Mapped[str] = mapped_column(String(50))
    source_credit_id: Mapped[str] = mapped_column(String(255))
    credit_type: Mapped[str] = mapped_column(String(10))
    character: Mapped[str | None] = mapped_column(String(500))
    job: Mapped[str | None] = mapped_column(String(255))
    department: Mapped[str | None] = mapped_column(String(100))
    ordering: Mapped[int | None] = mapped_column(Integer)


class SeriesImage(SeriesRow, Base):
    __tablename__ = "series_images"
    __table_args__ = (
        UniqueConstraint("subject_id", "source", "source_id", "image_type"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    source: Mapped[str] = mapped_column(String(50))
    source_id: Mapped[str] = mapped_column(String(500))
    image_type: Mapped[str] = mapped_column(String(30))
    original_url: Mapped[str] = mapped_column(String(1000))
    locale: Mapped[str | None] = mapped_column(String(20))
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    selected: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    rights_reference: Mapped[str] = mapped_column(String(500))


class SeriesExternalRating(SeriesRow, Base):
    __tablename__ = "series_external_ratings"
    __table_args__ = (
        UniqueConstraint("subject_id", "source"),
        CheckConstraint("scale_max > 0 AND score >= 0 AND score <= scale_max"),
        CheckConstraint("vote_count >= 0"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    source: Mapped[str] = mapped_column(String(50))
    score: Mapped[float] = mapped_column(Numeric(5, 2))
    scale_max: Mapped[float] = mapped_column(Numeric(5, 2))
    vote_count: Mapped[int] = mapped_column(Integer, server_default="0")
    source_assertion_id: Mapped[int] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SeriesReleaseEvent(SeriesRow, Base):
    __tablename__ = "series_release_events"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('SERIES_PREMIERE','SEASON_PREMIERE','EPISODE_AIR','STREAMING_RELEASE')"
        ),
        CheckConstraint(
            "state IN ('ANNOUNCED','CONFIRMED','POSTPONED','CANCELLED','OCCURRED')"
        ),
        CheckConstraint("provider_id IS NULL OR kind = 'STREAMING_RELEASE'"),
        CheckConstraint("precision = 'UNKNOWN' OR year IS NOT NULL"),
        CheckConstraint("precision NOT IN ('MONTH','DAY','TIME') OR month IS NOT NULL"),
        CheckConstraint("precision NOT IN ('DAY','TIME') OR day IS NOT NULL"),
        CheckConstraint(
            "(precision = 'UNKNOWN' AND year IS NULL AND month IS NULL AND day IS NULL AND scheduled_at IS NULL) OR (year BETWEEN 1 AND 9999 AND ((precision = 'YEAR' AND month IS NULL AND day IS NULL AND scheduled_at IS NULL) OR (precision = 'MONTH' AND month BETWEEN 1 AND 12 AND day IS NULL AND scheduled_at IS NULL) OR (precision IN ('DAY','TIME') AND month BETWEEN 1 AND 12 AND day BETWEEN 1 AND CASE WHEN month = 2 THEN CASE WHEN year % 4 = 0 AND (year % 100 <> 0 OR year % 400 = 0) THEN 29 ELSE 28 END WHEN month IN (4,6,9,11) THEN 30 ELSE 31 END AND ((precision = 'DAY' AND scheduled_at IS NULL) OR (precision = 'TIME' AND scheduled_at IS NOT NULL AND source_timezone IS NOT NULL)))))",
            name="ck_series_event_date",
        ),
        Index("ix_series_event_calendar", "country", "kind", "year", "month", "day"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    event_key: Mapped[str] = mapped_column(String(255))
    kind: Mapped[str] = mapped_column(String(30))
    country: Mapped[str] = mapped_column(String(2), server_default="ZZ")
    provider_id: Mapped[int | None] = mapped_column(
        ForeignKey("ott_platforms.id", ondelete="RESTRICT"), index=True
    )
    year: Mapped[int | None] = mapped_column(Integer)
    month: Mapped[int | None] = mapped_column(Integer)
    day: Mapped[int | None] = mapped_column(Integer)
    precision: Mapped[str] = mapped_column(String(10), server_default="UNKNOWN")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_timezone: Mapped[str | None] = mapped_column(String(60))
    audio_locale: Mapped[str | None] = mapped_column(String(20))
    subtitle_locale: Mapped[str | None] = mapped_column(String(20))
    state: Mapped[str] = mapped_column(String(20), server_default="ANNOUNCED")
    is_current: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    accepted_assertion_id: Mapped[int] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )
    supersedes_event_id: Mapped[int | None] = mapped_column(
        ForeignKey("series_release_events.id", ondelete="RESTRICT"), index=True
    )


Index(
    "uq_series_current_event",
    SeriesReleaseEvent.subject_id,
    SeriesReleaseEvent.event_key,
    unique=True,
    postgresql_where=text("is_current"),
    sqlite_where=text("is_current"),
)


class SeriesAvailabilityObservation(SeriesRow, Base):
    __tablename__ = "series_availability_observations"
    __table_args__ = (
        CheckConstraint("state IN ('PRESENT','ABSENT','UNKNOWN')"),
        CheckConstraint("offer_type IN ('SUBSCRIPTION','FREE','ADS','RENT','BUY')"),
        CheckConstraint("length(country) = 2"),
        Index("ix_series_observation_history", "subject_id", "observed_at"),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("ott_platforms.id", ondelete="RESTRICT"), index=True
    )
    country: Mapped[str] = mapped_column(String(2))
    offer_type: Mapped[str] = mapped_column(String(20))
    state: Mapped[str] = mapped_column(String(20))
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_assertion_id: Mapped[int] = mapped_column(
        ForeignKey("series_source_assertions.id", ondelete="RESTRICT"), index=True
    )
    source_scope: Mapped[str] = mapped_column(String(20))
    complete: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True)


class SeriesOfferDecision(SeriesRow, Base):
    __tablename__ = "series_offer_decisions"
    __table_args__ = (
        CheckConstraint(
            "identity_confidence BETWEEN 0 AND 100 AND platform_confidence BETWEEN 0 AND 100 AND date_confidence BETWEEN 0 AND 100"
        ),
    )
    observation_id: Mapped[int] = mapped_column(
        ForeignKey("series_availability_observations.id", ondelete="RESTRICT"),
        index=True,
    )
    decision: Mapped[str] = mapped_column(String(20))
    policy_version: Mapped[str] = mapped_column(String(50))
    reason: Mapped[str] = mapped_column(String(500))
    identity_confidence: Mapped[int] = mapped_column(Integer, server_default="0")
    platform_confidence: Mapped[int] = mapped_column(Integer, server_default="0")
    date_confidence: Mapped[int] = mapped_column(Integer, server_default="0")
    manual_override_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )


class SeriesOffer(SeriesRow, Base):
    __tablename__ = "series_offers"
    __table_args__ = (
        UniqueConstraint("subject_id", "provider_id", "country", "offer_type"),
        CheckConstraint(
            "effective_end IS NULL OR effective_start IS NULL OR effective_end >= effective_start"
        ),
        CheckConstraint("state IN ('PRESENT','ABSENT','UNKNOWN')"),
        CheckConstraint("offer_type IN ('SUBSCRIPTION','FREE','ADS','RENT','BUY')"),
        Index(
            "ix_series_offer_country", "provider_id", "country", "state", "checked_at"
        ),
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("series_subjects.id", ondelete="RESTRICT"), index=True
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("ott_platforms.id", ondelete="RESTRICT"), index=True
    )
    country: Mapped[str] = mapped_column(String(2))
    offer_type: Mapped[str] = mapped_column(String(20))
    state: Mapped[str] = mapped_column(String(20))
    first_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    checked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    effective_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    effective_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    decision_id: Mapped[int] = mapped_column(
        ForeignKey("series_offer_decisions.id", ondelete="RESTRICT"), index=True
    )
    link_kind: Mapped[str | None] = mapped_column(String(30))
    watch_url: Mapped[str | None] = mapped_column(String(1000))
    review_locked: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    revision: Mapped[int] = mapped_column(Integer, server_default="1")


class SeriesUserState(TimestampMixin, Base):
    __tablename__ = "series_user_state"
    __table_args__ = (
        CheckConstraint(
            "watchlist_status IN ('PLAN_TO_WATCH','WATCHING','ON_HOLD','COMPLETED','DROPPED')"
        ),
        Index("ix_series_user_state_updated", "user_id", "updated_at"),
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), primary_key=True, index=True
    )
    watchlist_status: Mapped[str] = mapped_column(String(20))
    revision: Mapped[int] = mapped_column(Integer, server_default="1")


class SeriesEpisodeProgress(TimestampMixin, Base):
    __tablename__ = "series_episode_progress"
    __table_args__ = (
        CheckConstraint("position_seconds IS NULL OR position_seconds >= 0"),
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    episode_id: Mapped[int] = mapped_column(
        ForeignKey("series_episodes.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    )
    watched: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    position_seconds: Mapped[int | None] = mapped_column(Integer)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revision: Mapped[int] = mapped_column(Integer, server_default="1")


class SeriesCommunityRating(SeriesRow, Base):
    __tablename__ = "series_community_ratings"
    __table_args__ = (
        UniqueConstraint("user_id", "tv_show_id"),
        CheckConstraint(
            "rating >= 1 AND rating <= 10 AND rating * 2 = CAST(rating * 2 AS INTEGER)"
        ),
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), index=True
    )
    rating: Mapped[float] = mapped_column(Numeric(3, 1))


class SeriesAuditEvent(SeriesRow, Base):
    __tablename__ = "series_audit_events"
    actor_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    actor_kind: Mapped[str] = mapped_column(String(20))
    entity: Mapped[str] = mapped_column(String(100))
    operation: Mapped[str] = mapped_column(String(50))
    before: Mapped[dict | None] = mapped_column(DATA)
    after: Mapped[dict | None] = mapped_column(DATA)
    reason: Mapped[str] = mapped_column(String(500))


class SeriesGenreSourceMap(SeriesRow, Base):
    __tablename__ = "series_genre_source_map"
    __table_args__ = (UniqueConstraint("source", "source_genre_id"),)
    source: Mapped[str] = mapped_column(String(50))
    source_genre_id: Mapped[str] = mapped_column(String(100))
    genre_id: Mapped[int] = mapped_column(
        ForeignKey("genres.id", ondelete="RESTRICT"), index=True
    )


class SeriesProviderSourceMap(SeriesRow, Base):
    __tablename__ = "series_provider_source_map"
    __table_args__ = (UniqueConstraint("source", "external_provider_id"),)
    source: Mapped[str] = mapped_column(String(50))
    external_provider_id: Mapped[str] = mapped_column(String(100))
    platform_id: Mapped[int] = mapped_column(
        ForeignKey("ott_platforms.id", ondelete="RESTRICT"), index=True
    )


class SeriesProductionCompany(Base):
    __tablename__ = "series_production_companies"
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), primary_key=True
    )
    production_company_id: Mapped[int] = mapped_column(
        ForeignKey("production_companies.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    )


class SeriesProductionCountry(Base):
    __tablename__ = "series_production_countries"
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="RESTRICT"), primary_key=True
    )
    production_country_id: Mapped[int] = mapped_column(
        ForeignKey("production_countries.id", ondelete="RESTRICT"),
        primary_key=True,
        index=True,
    )
