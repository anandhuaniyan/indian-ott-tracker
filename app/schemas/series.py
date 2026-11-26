"""Bounded series API contracts; unknown dates and availability stay explicit."""

from datetime import date, datetime
from typing import Generic, Literal, TypeVar
from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None = None


class DateValue(BaseModel):
    value: date | None = None
    precision: Literal["DAY", "UNKNOWN"] = "UNKNOWN"


class Classification(BaseModel):
    anime: str = "UNKNOWN"
    distribution: list[str] = []


class Availability(BaseModel):
    country: str
    coverage: str
    state: str = "UNKNOWN"
    availability_status: Literal["available_now", "coming_soon", "expired", "unknown"] = "unknown"
    checked_at: datetime | None = None
    offers: list[dict] = []


class SeriesSummary(BaseModel):
    id: int
    kind: Literal["series"] = "series"
    name: str
    original_name: str | None = None
    canonical_path: str
    original_language: str | None = None
    status: str | None = None
    poster_path: str | None = None
    backdrop_path: str | None = None
    air_date: DateValue
    classification: Classification


class SeasonSummary(BaseModel):
    id: int
    season_number: int
    name: str
    air_date: date | None
    episode_count_reported: int | None
    episode_count_stored: int
    completeness: str


class EpisodeSummary(BaseModel):
    id: int
    episode_number: int
    name: str
    air_date: date | None
    runtime_minutes: int | None
    overview: str | None = None


class SeriesDetail(SeriesSummary):
    overview: str | None
    genres: list[dict]
    languages: list[str]
    credits: list[dict]
    ratings: list[dict]
    images: list[dict]
    seasons: Page[SeasonSummary]
    availability: Availability


class SeasonDetail(SeasonSummary):
    overview: str | None
    episodes: Page[EpisodeSummary]


class EpisodeDetail(EpisodeSummary):
    credits: list[dict]
    availability: Availability
    release_events: list[dict]


class WatchlistWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    watchlist_status: Literal[
        "PLAN_TO_WATCH", "WATCHING", "ON_HOLD", "COMPLETED", "DROPPED"
    ]
    revision: int = Field(ge=0)


class ProgressWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    watched: bool = Field(strict=True)
    revision: int = Field(ge=0)


class WatchlistEntry(BaseModel):
    series: SeriesSummary
    watchlist_status: str
    revision: int


class ProgressEntry(BaseModel):
    episode_id: int
    watched: bool
    completed_at: datetime | None
    revision: int
