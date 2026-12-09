"""Additive, OFF-by-default series catalogue. Existing movie endpoints are untouched."""

from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
import secrets
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.config.settings import settings
from app.core.rate_limit import limit as rate_limit
from app.database.connection import get_db
from app.models.series import (
    SeriesAvailabilityObservation,
    SeriesClassification,
    SeriesEpisode,
    SeriesExternalRating,
    SeriesImage,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesReleaseEvent,
    SeriesSeason,
    SeriesSubject,
)
from app.repositories import series_repository as repo
from app.schemas.series import (
    Availability,
    EpisodeDetail,
    EpisodeSummary,
    Page,
    SeasonDetail,
    SeasonSummary,
    SeriesDetail,
    SeriesSummary,
)


def require_series(request: Request, response: Response):
    if not settings.SERIES_ENABLED:
        raise HTTPException(404, "Not found")
    rate_limit(request, "series-public", 120, 60)
    response.headers["Cache-Control"] = "public, max-age=60"


router = APIRouter(
    prefix="/api/v1", tags=["Series"], dependencies=[Depends(require_series)]
)
Country = Query("IN", pattern=r"^[A-Z]{2}$")


@router.get("/series", response_model=Page[SeriesSummary])
def catalogue(
    q: str = Query("", max_length=200),
    country: str = Country,
    language: str | None = Query(None, max_length=50),
    genre: str | None = Query(None, max_length=100),
    provider: str | None = Query(None, max_length=100),
    platform: str | None = Query(None, max_length=100),
    distribution: str | None = Query(None, max_length=60),
    classification: Literal["anime"] | None = None,
    availability_status: str | None = Query(None, max_length=30),
    status: str | None = Query(None, max_length=50),
    year: int | None = Query(None, ge=1, le=9999),
    min_rating: float | None = Query(None, ge=0, le=10),
    rating: float | None = Query(None, ge=0, le=10),
    certification: str | None = Query(None, max_length=50),
    actor: str | None = Query(None, max_length=120),
    creator: str | None = Query(None, max_length=120),
    writer: str | None = Query(None, max_length=120),
    network: str | None = Query(None, max_length=120),
    date_from: date | None = None,
    date_to: date | None = None,
    sort: Literal["relevance", "latest", "name", "highest-rated", "popularity"] = "relevance",
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
):
    eff_provider = provider or platform
    eff_rating = min_rating if min_rating is not None else rating
    return repo.catalogue(
        db,
        q=q,
        country=country,
        language=language,
        genre=genre,
        provider=eff_provider,
        distribution=distribution,
        classification=classification,
        status=status,
        availability_status=availability_status,
        year=year,
        min_rating=eff_rating,
        certification=certification,
        actor=actor,
        creator=creator,
        writer=writer,
        network=network,
        date_from=date_from,
        date_to=date_to,
        sort=sort,
        cursor=cursor,
        limit=limit,
    )


@router.get("/anime", response_model=Page[SeriesSummary])
def anime(
    q: str = Query("", max_length=200),
    country: str = Country,
    language: str | None = Query(None, pattern=r"^[a-z]{2,3}$"),
    genre: str | None = Query(None, max_length=100),
    year: int | None = Query(None, ge=1, le=9999),
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return repo.catalogue(
        db,
        q=q,
        country=country,
        language=language,
        genre=genre,
        year=year,
        classification="anime",
        cursor=cursor,
        limit=limit,
    )


def event_item(event, subject, tz):
    instant = event.scheduled_at
    if instant is not None:
        instant = (
            instant.replace(tzinfo=timezone.utc) if instant.tzinfo is None else instant
        )
    when = (
        instant.astimezone(tz).date()
        if event.precision == "TIME"
        else date(event.year, event.month, event.day)
    )
    return dict(
        id=event.id,
        kind=event.kind,
        country=event.country,
        provider_id=event.provider_id,
        date=when,
        scheduled_at=instant,
        precision=event.precision,
        state=event.state,
        series_id=subject.tv_show_id
        or (
            subject.season.tv_show_id
            if subject.season
            else subject.episode.season.tv_show_id
        ),
        episode_id=subject.episode_id,
        season_id=subject.season_id
        or (subject.episode.season_id if subject.episode else None),
    )


def calendar_language_expression():
    # Mirror the existing shared input normalizer for legacy stored aliases.
    from app.models.tv_show import TVShow
    from app.services.languages import LANGUAGE_CODE_ALIASES

    code = func.lower(func.trim(TVShow.original_language))
    return case(LANGUAGE_CODE_ALIASES, value=code, else_=code)


@router.get("/series/calendar/languages", response_model=Page[dict])
def calendar_languages(db: Session = Depends(get_db)):
    """Original languages of public series, never audio/territory availability."""
    import re
    from app.models.language import Language
    from app.services.languages import language_name

    expression = calendar_language_expression()
    codes = {code for (code,) in repo.public_query(db).with_entities(expression).distinct().all()
             if code and re.fullmatch(r"[a-z]{2,3}", code)}
    names = {row.iso_639_1: row.english_name for row in db.query(Language).filter(
        Language.iso_639_1.in_(codes)
    ).all()} if codes else {}
    priority = {code: n for n, code in enumerate(("ml", "ta", "te", "hi", "kn", "en"))}
    items = [{"code": code, "name": language_name(code, names.get(code))} for code in codes]
    items.sort(key=lambda item: (priority.get(item["code"], 6), item["name"].casefold(), item["code"]))
    return {"items": items, "next_cursor": None}


@router.get("/series/calendar/providers", response_model=Page[dict])
def calendar_providers(db: Session = Depends(get_db)):
    """Canonical active choices; presence is not a territorial availability claim."""
    from app.models.ott_platform import OttPlatform

    rows = db.query(OttPlatform).filter(OttPlatform.is_active.is_(True)).order_by(
        OttPlatform.name, OttPlatform.id
    ).limit(501).all()
    if len(rows) > 500:
        raise HTTPException(503, "Provider catalogue exceeds supported bounds")
    return {"items": [{"id": p.id, "name": p.name, "slug": p.slug} for p in rows], "next_cursor": None}


@router.get("/series/calendar", response_model=Page[dict])
def calendar(
    from_date: date | None = Query(None, alias="from"),
    to_date: date | None = Query(None, alias="to"),
    country: str = Query("IN", pattern=r"^(?:[A-Z]{2}|ALL)$"),
    language: str | None = Query(None, max_length=20),
    provider: str | None = Query(None, min_length=1, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"),
    timezone_name: str = Query("Asia/Kolkata", alias="timezone", max_length=60),
    event_type: Literal[
        "EPISODE_AIR", "SEASON_PREMIERE", "SERIES_PREMIERE", "STREAMING_RELEASE"
    ] = "EPISODE_AIR",
    sort: Literal["local-date-id-asc"] = "local-date-id-asc",
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
):
    import re
    from app.services.languages import normalize_language_code

    if language is not None:
        norm_cal_lang = language.strip().lower()
        if norm_cal_lang in ("indian", "india", "in"):
            language = "indian"
        else:
            language = normalize_language_code(norm_cal_lang)
            if not re.fullmatch(r"[a-z]{2,3}", language or "") or not db.query(
                repo.public_query(db).filter(calendar_language_expression() == language).exists()
            ).scalar():
                raise HTTPException(422, "Unknown original language")
    platform = None
    if provider is not None:
        if event_type != "STREAMING_RELEASE":
            raise HTTPException(422, "Provider requires streaming release events")
        from app.models.ott_platform import OttPlatform

        platform = db.query(OttPlatform).filter(
            OttPlatform.slug == provider, OttPlatform.is_active.is_(True)
        ).first()
        if platform is None:
            raise HTTPException(422, "Unknown or inactive provider")
    try:
        tz = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError):
        raise HTTPException(422, "Invalid timezone") from None
    start = from_date or datetime.now(tz).date()
    end = to_date or start + timedelta(days=30)
    if end < start or (end - start).days > 30:
        raise HTTPException(422, "Calendar range must be between 1 and 31 days")
    binding = repo.binding_for(
        ["calendar-language-v1", start, end, country, timezone_name, event_type, language,
         provider, platform.id if platform else None, sort]
    )
    query = (
        db.query(SeriesReleaseEvent, SeriesSubject)
        .join(SeriesSubject, SeriesSubject.id == SeriesReleaseEvent.subject_id)
        .filter(
            SeriesReleaseEvent.kind == event_type,
            SeriesReleaseEvent.is_current.is_(True),
            SeriesReleaseEvent.state.in_(["CONFIRMED", "OCCURRED"]),
            SeriesReleaseEvent.precision.in_(["DAY", "TIME"]),
        )
    )
    if country != "ALL":
        query = (
            query.filter(SeriesReleaseEvent.country == country)
            if event_type == "STREAMING_RELEASE"
            else query.filter(SeriesReleaseEvent.country.in_([country, "ZZ"]))
        )
    if platform is not None:
        query = query.filter(SeriesReleaseEvent.provider_id == platform.id)
    from app.models.tv_show import TVShow

    public_show_query = repo.public_query(db)
    if language is not None:
        norm_cal_lang = language.strip().lower()
        if norm_cal_lang in ("indian", "india", "in"):
            from app.services.languages import INDIAN_ORIGINAL_LANGUAGE_CODES
            public_show_query = public_show_query.filter(
                calendar_language_expression().in_(INDIAN_ORIGINAL_LANGUAGE_CODES)
            )
        elif norm_cal_lang not in ("all", ""):
            public_show_query = public_show_query.filter(calendar_language_expression() == norm_cal_lang)
    public_shows = public_show_query.with_entities(TVShow.id)
    public_seasons = select(SeriesSeason.id).where(
        SeriesSeason.tv_show_id.in_(public_shows), SeriesSeason.visibility == "PUBLIC"
    )
    public_episodes = select(SeriesEpisode.id).where(
        SeriesEpisode.season_id.in_(public_seasons),
        SeriesEpisode.visibility == "PUBLIC",
    )
    query = query.filter(
        or_(
            SeriesSubject.tv_show_id.in_(public_shows),
            SeriesSubject.season_id.in_(public_seasons),
            SeriesSubject.episode_id.in_(public_episodes),
        )
    )
    # Date-only events are range-filtered in SQL. TIME uses the actual instant,
    # not a fabricated local midnight, before final IANA timezone conversion.
    numeric_day = (
        SeriesReleaseEvent.year * 10000
        + SeriesReleaseEvent.month * 100
        + SeriesReleaseEvent.day
    )
    key_date = lambda value: value.year * 10000 + value.month * 100 + value.day
    try:
        utc_start = datetime.combine(start, datetime.min.time(), tzinfo=tz).astimezone(
            timezone.utc
        )
        utc_end = datetime.combine(
            end + timedelta(days=1), datetime.min.time(), tzinfo=tz
        ).astimezone(timezone.utc)
    except (OverflowError, ValueError):
        raise HTTPException(
            422, "Calendar date is outside the supported range"
        ) from None
    query = query.filter(
        or_(
            (SeriesReleaseEvent.precision == "DAY")
            & numeric_day.between(key_date(start), key_date(end)),
            (SeriesReleaseEvent.precision == "TIME")
            & (SeriesReleaseEvent.scheduled_at >= utc_start)
            & (SeriesReleaseEvent.scheduled_at < utc_end),
        )
    )
    # At most 31 local-day UTC intervals. This portable CASE uses the same
    # ZoneInfo rules as response formatting, including DST and fractional zones.
    # PostgreSQL sorts/seeks; only limit+1 event/subject rows enter Python.
    # Retain the existing [ISO local date, id] filter-bound cursor contract.
    intervals = []
    local_day = start
    while local_day <= end:
        lower = datetime.combine(local_day, datetime.min.time(), tzinfo=tz).astimezone(
            timezone.utc
        )
        upper = datetime.combine(
            local_day + timedelta(days=1), datetime.min.time(), tzinfo=tz
        ).astimezone(timezone.utc)
        intervals.append(
            (
                (SeriesReleaseEvent.scheduled_at >= lower)
                & (SeriesReleaseEvent.scheduled_at < upper),
                key_date(local_day),
            )
        )
        local_day += timedelta(days=1)
    local_key = case(
        (SeriesReleaseEvent.precision == "DAY", numeric_day),
        else_=case(*intervals),
    )
    if cursor:
        key = repo.cursor_decode(cursor, binding)
        try:
            if len(key) != 2 or type(key[1]) is not int:
                raise ValueError()
            parsed_date = date.fromisoformat(key[0])
        except (ValueError, TypeError):
            raise HTTPException(422, "Invalid cursor key") from None
        query = query.filter(
            (local_key > key_date(parsed_date))
            | ((local_key == key_date(parsed_date)) & (SeriesReleaseEvent.id > key[1]))
        )
    rows = (
        query.options(
            selectinload(SeriesSubject.season),
            selectinload(SeriesSubject.episode).selectinload(SeriesEpisode.season),
        )
        .order_by(local_key, SeriesReleaseEvent.id)
        .limit(limit + 1)
        .all()
    )
    items = [event_item(event, subject, tz) for event, subject in rows]
    return {
        "items": items[:limit],
        "next_cursor": (
            repo.cursor_encode(
                [items[limit - 1]["date"].isoformat(), items[limit - 1]["id"]], binding
            )
            if len(items) > limit
            else None
        ),
    }


def _series_public_languages(db: Session) -> list[dict]:
    """Return non-empty public TV series languages formatted identically to Movies."""
    from app.services.languages import LANGUAGE_CONFIG

    enabled = tuple(item for item in LANGUAGE_CONFIG if item.enabled)
    enabled_codes = tuple(item.code for item in enabled)
    expression = calendar_language_expression()
    rows = (
        repo.public_query(db)
        .filter(expression.in_(enabled_codes))
        .with_entities(expression, func.count(func.distinct(repo.TVShow.id)))
        .group_by(expression)
        .all()
    )
    counts = {code: int(total or 0) for code, total in rows}
    items = []
    for definition in enabled:
        count = counts.get(definition.code, 0)
        if not count:
            continue
        items.append(
            {
                "code": definition.code,
                "name": definition.display_name,
                "slug": definition.slug,
                "region": definition.group,
                "group": definition.tier,
                "enabled": definition.enabled,
                "series_count": count,
            }
        )
    return items


@router.get("/series/calendar/{period}")
def series_period_calendar(
    period: str,
    month: str | None = Query(None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    language: str | None = Query(None, max_length=30),
    provider: str | None = Query(None, max_length=100),
    series_type: str | None = Query(None, alias="type", pattern=r"^(?:all|series|anime)$"),
    db: Session = Depends(get_db),
):
    """Date-grouped Series & Anime calendar matching Movies /api/v1/calendar/{period}."""
    from app.models.ott_platform import OttPlatform
    from app.models.tv_show import TVShow
    from app.services.languages import (
        INDIAN_ORIGINAL_LANGUAGE_CODES,
        language_name,
        normalize_language_code,
    )
    from app.services.ott_providers import normalize_platform, platform_slug
    from app.services.release_status import site_date

    today = site_date()
    monday = today - timedelta(days=today.weekday())
    this_month = today.replace(day=1)
    previous_month = (this_month - timedelta(days=1)).replace(day=1)
    next_month = this_month.replace(
        day=monthrange(this_month.year, this_month.month)[1]
    ) + timedelta(days=1)
    after_next = next_month.replace(
        day=monthrange(next_month.year, next_month.month)[1]
    ) + timedelta(days=1)
    ranges = {
        "previous-week": (monday - timedelta(days=7), monday),
        "this-week": (monday, monday + timedelta(days=7)),
        "next-week": (monday + timedelta(days=7), monday + timedelta(days=14)),
        "previous-month": (previous_month, this_month),
        "this-month": (this_month, next_month),
        "next-month": (next_month, after_next),
        "upcoming": (today, today + timedelta(days=30)),
        "recent": (today - timedelta(days=14), today + timedelta(days=1)),
    }
    if period not in ranges:
        raise HTTPException(404, "Unknown calendar period")

    if month:
        start = datetime.strptime(f"{month}-01", "%Y-%m-%d").date()
        end = start.replace(day=monthrange(start.year, start.month)[1]) + timedelta(
            days=1
        )
    else:
        start, end = ranges[period]

    raw_lang = (language or "all").strip().lower()
    if raw_lang in ("indian", "india", "in"):
        normalized_language = "indian"
    elif raw_lang in ("all", ""):
        normalized_language = "all"
    elif raw_lang == "anime":
        normalized_language = "anime"
    else:
        normalized_language = normalize_language_code(raw_lang) or "all"

    effective_type = (series_type or "all").strip().lower()
    provider_slug_filter = provider.strip().lower() if provider else ""
    if provider_slug_filter in ("all", ""):
        provider_slug_filter = ""

    # Filter eligible PUBLIC shows first using strict original-language & type isolation
    show_query = repo.public_query(db)
    expr = calendar_language_expression()
    if normalized_language == "indian":
        show_query = show_query.filter(expr.in_(INDIAN_ORIGINAL_LANGUAGE_CODES))
    elif normalized_language == "anime":
        anime_ids = select(SeriesClassification.tv_show_id).where(
            SeriesClassification.scheme == "anime",
            SeriesClassification.value == "anime",
            SeriesClassification.review_state == "CONFIRMED",
        )
        show_query = show_query.filter(TVShow.id.in_(anime_ids))
    elif normalized_language != "all":
        show_query = show_query.filter(expr == normalized_language)

    if effective_type == "anime":
        anime_ids = select(SeriesClassification.tv_show_id).where(
            SeriesClassification.scheme == "anime",
            SeriesClassification.value == "anime",
            SeriesClassification.review_state == "CONFIRMED",
        )
        show_query = show_query.filter(TVShow.id.in_(anime_ids))
    elif effective_type == "series":
        anime_ids = select(SeriesClassification.tv_show_id).where(
            SeriesClassification.scheme == "anime",
            SeriesClassification.value == "anime",
            SeriesClassification.review_state == "CONFIRMED",
        )
        show_query = show_query.filter(~TVShow.id.in_(anime_ids))

    eligible_shows = {show.id: show for show in show_query.all()}
    eligible_ids = set(eligible_shows.keys())

    # Active OTT platform lookup for clean platform display names & slugs
    platform_rows = (
        db.query(OttPlatform)
        .filter(OttPlatform.is_active.is_(True))
        .order_by(OttPlatform.name, OttPlatform.id)
        .all()
    )
    platforms_by_id = {row.id: row for row in platform_rows}
    providers_catalog = [
        {"id": row.id, "name": row.name, "slug": row.slug}
        for row in platform_rows
    ]

    ist = ZoneInfo("Asia/Kolkata")
    end_inclusive = end - timedelta(days=1)

    ott_groups: dict[tuple[int, int | None, date], dict] = {}
    premiere_groups: dict[tuple[int, int | None, date], dict] = {}

    if eligible_ids:
        eligible_seasons_subq = select(SeriesSeason.id).where(
            SeriesSeason.tv_show_id.in_(eligible_ids),
            SeriesSeason.visibility == "PUBLIC",
        )
        eligible_episodes_subq = select(SeriesEpisode.id).where(
            SeriesEpisode.season_id.in_(eligible_seasons_subq),
            SeriesEpisode.visibility == "PUBLIC",
        )
        utc_start = datetime.combine(start, datetime.min.time(), tzinfo=ist).astimezone(timezone.utc)
        utc_end = datetime.combine(end, datetime.min.time(), tzinfo=ist).astimezone(timezone.utc)
        numeric_day = (
            SeriesReleaseEvent.year * 10000
            + SeriesReleaseEvent.month * 100
            + SeriesReleaseEvent.day
        )
        key_date = lambda val: val.year * 10000 + val.month * 100 + val.day

        event_rows = (
            db.query(SeriesReleaseEvent, SeriesSubject)
            .join(SeriesSubject, SeriesSubject.id == SeriesReleaseEvent.subject_id)
            .options(
                selectinload(SeriesSubject.season),
                selectinload(SeriesSubject.episode).selectinload(SeriesEpisode.season),
            )
            .filter(
                SeriesReleaseEvent.is_current.is_(True),
                SeriesReleaseEvent.state.in_(["CONFIRMED", "OCCURRED"]),
                SeriesReleaseEvent.precision.in_(["DAY", "TIME"]),
                or_(
                    SeriesSubject.tv_show_id.in_(eligible_ids),
                    SeriesSubject.season_id.in_(eligible_seasons_subq),
                    SeriesSubject.episode_id.in_(eligible_episodes_subq),
                ),
                or_(
                    (SeriesReleaseEvent.precision == "DAY")
                    & numeric_day.between(key_date(start), key_date(end_inclusive)),
                    (SeriesReleaseEvent.precision == "TIME")
                    & (SeriesReleaseEvent.scheduled_at >= utc_start)
                    & (SeriesReleaseEvent.scheduled_at < utc_end),
                ),
            )
            .all()
        )

        # Batch metadata: anime flags, ratings, season lookup
        confirmed_anime_ids = {
            row[0]
            for row in db.query(SeriesClassification.tv_show_id)
            .filter(
                SeriesClassification.tv_show_id.in_(eligible_ids),
                SeriesClassification.scheme == "anime",
                SeriesClassification.value == "anime",
                SeriesClassification.review_state == "CONFIRMED",
            )
            .all()
        }

        subject_rows = (
            db.query(SeriesSubject.id, SeriesSubject.tv_show_id)
            .filter(SeriesSubject.tv_show_id.in_(eligible_ids))
            .all()
        )
        subject_to_show = {sid: tid for sid, tid in subject_rows if tid is not None}
        rating_by_show: dict[int, float] = {}
        if subject_to_show:
            for r in (
                db.query(SeriesExternalRating)
                .filter(SeriesExternalRating.subject_id.in_(list(subject_to_show.keys())))
                .all()
            ):
                tid = subject_to_show.get(r.subject_id)
                if tid is None or not r.scale_max:
                    continue
                scaled = round((float(r.score) / float(r.scale_max)) * 10.0, 1)
                if tid not in rating_by_show or r.source.lower() == "imdb":
                    rating_by_show[tid] = scaled

        season_lookup: dict[tuple[int, int], SeriesSeason] = {}
        for ss in (
            db.query(SeriesSeason)
            .filter(
                SeriesSeason.tv_show_id.in_(eligible_ids),
                SeriesSeason.visibility == "PUBLIC",
            )
            .all()
        ):
            season_lookup[(ss.tv_show_id, ss.season_number)] = ss

        def _base_card(show: TVShow, rel_date: date, season_obj: SeriesSeason | None, event_kind: str) -> dict:
            norm_lang = normalize_language_code(show.original_language) or show.original_language
            season_num = season_obj.season_number if season_obj else None
            if season_num is None and show.number_of_seasons == 1:
                season_num = 1
            season_label = (
                "Specials"
                if season_num == 0
                else (f"Season {season_num}" if season_num is not None else "Series")
            )
            poster_path = (
                season_obj.poster_path
                if season_obj and season_obj.poster_path
                else show.poster_path
            )
            poster_url = (
                f"https://image.tmdb.org/t/p/w342{poster_path}"
                if poster_path and poster_path.startswith("/")
                else poster_path
            )
            rating_val = rating_by_show.get(show.id)
            if rating_val is None and show.vote_average is not None and show.vote_average > 0:
                rating_val = round(float(show.vote_average), 1)
            return {
                "id": show.id,
                "slug": str(show.id),
                "title": show.name,
                "name": show.name,
                "original_name": show.original_name,
                "poster_path": poster_path,
                "poster_url": poster_url,
                "language": norm_lang,
                "original_language": norm_lang,
                "language_name": language_name(norm_lang),
                "season_number": season_num,
                "season_label": season_label,
                "episode_count": season_obj.episode_count if season_obj else None,
                "event_kind": event_kind,
                "is_anime": show.id in confirmed_anime_ids,
                "rating": rating_val,
                "release_date": rel_date,
                "theatrical_release_date": rel_date,
                "ott_release_date": rel_date,
                "url": f"/series/{show.id}",
            }

        KIND_PRIORITY = {"SERIES_PREMIERE": 0, "SEASON_PREMIERE": 1, "EPISODE_AIR": 2}

        for event, subject in event_rows:
            if event.precision == "DAY":
                local_date = date(event.year, event.month, event.day)
            else:
                sched = (
                    event.scheduled_at
                    if event.scheduled_at.tzinfo
                    else event.scheduled_at.replace(tzinfo=timezone.utc)
                )
                local_date = sched.astimezone(ist).date()
            if not (start <= local_date < end):
                continue

            season_obj = None
            if subject.tv_show_id is not None:
                show_id = subject.tv_show_id
                season_obj = season_lookup.get((show_id, 1))
            elif subject.season is not None:
                season_obj = subject.season
                show_id = season_obj.tv_show_id
            elif subject.episode is not None and subject.episode.season is not None:
                season_obj = subject.episode.season
                show_id = season_obj.tv_show_id
            else:
                continue

            show = eligible_shows.get(show_id)
            if show is None:
                continue

            season_key = season_obj.season_number if season_obj else None
            group_key = (show.id, season_key, local_date)

            if event.kind == "STREAMING_RELEASE":
                if event.country not in ("IN", "ZZ"):
                    continue
                plat_row = platforms_by_id.get(event.provider_id) if event.provider_id else None
                raw_plat_name = plat_row.name if plat_row else None
                norm_plat = normalize_platform(raw_plat_name) if raw_plat_name else None
                if not norm_plat:
                    continue
                plat_slug_val = plat_row.slug if plat_row else platform_slug(norm_plat)
                if provider_slug_filter and plat_slug_val != provider_slug_filter:
                    continue
                card = ott_groups.setdefault(
                    group_key,
                    _base_card(show, local_date, season_obj, "STREAMING_RELEASE")
                    | {
                        "ott_platform_slug": plat_slug_val,
                        "ott_releases": [],
                        "ott_platforms": [],
                        "platforms": [],
                        "ott_platform": None,
                    },
                )
                release_entry = {
                    "platform": norm_plat,
                    "slug": plat_slug_val,
                    "release_date": local_date,
                    "country": event.country,
                }
                if not any(
                    r["platform"] == release_entry["platform"]
                    and r["release_date"] == release_entry["release_date"]
                    for r in card["ott_releases"]
                ):
                    card["ott_releases"].append(release_entry)
            else:
                existing = premiere_groups.get(group_key)
                if existing is None:
                    card = _base_card(show, local_date, season_obj, event.kind)
                    card["episodes_on_date"] = 1 if event.kind == "EPISODE_AIR" else None
                    premiere_groups[group_key] = card
                else:
                    if KIND_PRIORITY.get(event.kind, 9) < KIND_PRIORITY.get(existing["event_kind"], 9):
                        existing["event_kind"] = event.kind
                    if event.kind == "EPISODE_AIR":
                        existing["episodes_on_date"] = (existing.get("episodes_on_date") or 0) + 1
                        existing["episode_count"] = existing["episodes_on_date"]

        # Supplement OTT bucket from confirmed SeriesOffer effective_start when missing
        offer_rows = (
            db.query(SeriesOffer, SeriesSubject)
            .join(SeriesSubject, SeriesSubject.id == SeriesOffer.subject_id)
            .options(
                selectinload(SeriesSubject.season),
                selectinload(SeriesSubject.episode).selectinload(SeriesEpisode.season),
            )
            .filter(
                SeriesOffer.state == "PRESENT",
                SeriesOffer.country == "IN",
                SeriesOffer.offer_type.in_(["SUBSCRIPTION", "FREE", "ADS"]),
                SeriesOffer.effective_start.is_not(None),
                SeriesOffer.effective_start >= utc_start,
                SeriesOffer.effective_start < utc_end,
                or_(
                    SeriesSubject.tv_show_id.in_(eligible_ids),
                    SeriesSubject.season_id.in_(eligible_seasons_subq),
                ),
            )
            .all()
        )
        for offer, subject in offer_rows:
            eff_start = (
                offer.effective_start
                if offer.effective_start.tzinfo
                else offer.effective_start.replace(tzinfo=timezone.utc)
            )
            local_date = eff_start.astimezone(ist).date()
            if not (start <= local_date < end):
                continue
            season_obj = subject.season if subject.season is not None else None
            show_id = (
                subject.tv_show_id
                if subject.tv_show_id is not None
                else (season_obj.tv_show_id if season_obj else None)
            )
            show = eligible_shows.get(show_id)
            if show is None:
                continue
            plat_row = platforms_by_id.get(offer.provider_id)
            norm_plat = normalize_platform(plat_row.name) if plat_row else None
            if not norm_plat:
                continue
            plat_slug_val = plat_row.slug if plat_row else platform_slug(norm_plat)
            if provider_slug_filter and plat_slug_val != provider_slug_filter:
                continue
            season_key = season_obj.season_number if season_obj else None
            group_key = (show.id, season_key, local_date)
            card = ott_groups.setdefault(
                group_key,
                _base_card(show, local_date, season_obj, "STREAMING_RELEASE")
                | {
                    "ott_platform_slug": plat_slug_val,
                    "ott_releases": [],
                    "ott_platforms": [],
                    "platforms": [],
                    "ott_platform": None,
                },
            )
            release_entry = {
                "platform": norm_plat,
                "slug": plat_slug_val,
                "release_date": local_date,
                "country": offer.country,
            }
            if not any(
                r["platform"] == release_entry["platform"]
                and r["release_date"] == release_entry["release_date"]
                for r in card["ott_releases"]
            ):
                card["ott_releases"].append(release_entry)

        # Supplement premieres with SeriesSeason.air_date / TVShow.first_air_date when no event exists
        for ss in season_lookup.values():
            if ss.air_date and start <= ss.air_date < end:
                show = eligible_shows.get(ss.tv_show_id)
                if show is None:
                    continue
                gkey = (show.id, ss.season_number, ss.air_date)
                if gkey not in premiere_groups:
                    ev_kind = "SERIES_PREMIERE" if ss.season_number == 1 else "SEASON_PREMIERE"
                    premiere_groups[gkey] = _base_card(show, ss.air_date, ss, ev_kind)

        for show in eligible_shows.values():
            if show.first_air_date and start <= show.first_air_date < end:
                if not any(k[0] == show.id and k[2] == show.first_air_date for k in premiere_groups):
                    ss = season_lookup.get((show.id, 1))
                    premiere_groups[(show.id, ss.season_number if ss else 1, show.first_air_date)] = _base_card(
                        show, show.first_air_date, ss, "SERIES_PREMIERE"
                    )

    ott_items = list(ott_groups.values())
    for item in ott_items:
        plats = sorted({r["platform"] for r in item["ott_releases"]})
        item["ott_platforms"] = plats
        item["platforms"] = plats
        item["ott_platform"] = ", ".join(plats)
    ott_items.sort(key=lambda v: (v["ott_release_date"], v["title"].casefold(), v["id"]))

    premiere_items = list(premiere_groups.values())
    premiere_items.sort(key=lambda v: (v["release_date"], v["title"].casefold(), v["id"]))

    return {
        "period": period,
        "today": today,
        "start_date": start,
        "end_date": end_inclusive,
        "language": normalized_language,
        "provider": provider_slug_filter or "all",
        "type": effective_type,
        "languages": _series_public_languages(db),
        "providers": providers_catalog,
        "ott": {"items": ott_items, "total": len(ott_items)},
        "premieres": {"items": premiere_items, "total": len(premiere_items)},
    }


@router.get("/series/{series_id}", response_model=SeriesDetail)
def detail(
    series_id: int = Path(gt=0), country: str = Country, db: Session = Depends(get_db)
):
    show = repo.get_show(db, series_id)
    sid = repo.subject_id(db, tv_show_id=series_id)
    classifications = (
        db.query(SeriesClassification).filter_by(tv_show_id=series_id).all()
    )
    return {
        **repo.summary(show, classifications),
        "overview": show.overview,
        "genres": [dict(id=g.id, name=g.name, slug=g.slug) for g in show.genres],
        "languages": [l.iso_639_1 for l in show.languages],
        "credits": repo.credits(db, sid),
        "ratings": [
            dict(
                source=r.source,
                score=r.score,
                scale_max=r.scale_max,
                vote_count=r.vote_count,
                checked_at=r.checked_at,
            )
            for r in db.query(SeriesExternalRating).filter_by(subject_id=sid).limit(20)
        ],
        "images": [
            dict(
                image_type=i.image_type,
                original_url=i.original_url,
                width=i.width,
                height=i.height,
                source=i.source,
            )
            for i in db.query(SeriesImage)
            .filter_by(subject_id=sid)
            .order_by(SeriesImage.id)
            .limit(20)
        ],
        "seasons": seasons(series_id=series_id, limit=20, cursor=None, db=db),
        "availability": repo.availability(db, sid, country, "SERIES_ONLY"),
    }


@router.get("/series/{series_id}/seasons", response_model=Page[SeasonSummary])
def seasons(
    series_id: int = Path(gt=0),
    limit: int = Query(24, ge=1, le=50),
    cursor: str | None = Query(None, max_length=2048),
    db: Session = Depends(get_db),
):
    repo.get_show(db, series_id)
    return repo.hierarchy_page(
        db,
        SeriesSeason,
        SeriesSeason.tv_show_id == series_id,
        SeriesSeason.season_number,
        ["seasons", series_id],
        limit,
        cursor,
        lambda rows: repo.season_items(db, rows),
    )


@router.get("/series/{series_id}/seasons/{season_number}", response_model=SeasonDetail)
def season_detail(
    series_id: int = Path(gt=0),
    season_number: int = Path(ge=0),
    db: Session = Depends(get_db),
):
    season = repo.get_season(db, series_id, season_number)
    return {
        **repo.season_items(db, [season])[0],
        "overview": season.overview,
        "episodes": episodes(series_id, season_number, 24, None, False, db),
    }


@router.get(
    "/series/{series_id}/seasons/{season_number}/episodes",
    response_model=Page[EpisodeSummary],
)
def episodes(
    series_id: int = Path(gt=0),
    season_number: int = Path(ge=0),
    limit: int = Query(24, ge=1, le=50),
    cursor: str | None = Query(None, max_length=2048),
    spoilers: bool = False,
    db: Session = Depends(get_db),
):
    season = repo.get_season(db, series_id, season_number)
    return repo.hierarchy_page(
        db,
        SeriesEpisode,
        SeriesEpisode.season_id == season.id,
        SeriesEpisode.episode_number,
        ["episodes", season.id, spoilers],
        limit,
        cursor,
        lambda rows: [repo.episode_item(r, spoilers) for r in rows],
    )


@router.get(
    "/series/{series_id}/seasons/{season_number}/episodes/{episode_number}",
    response_model=EpisodeDetail,
)
def episode_detail(
    series_id: int = Path(gt=0),
    season_number: int = Path(ge=0),
    episode_number: int = Path(ge=0),
    country: str = Country,
    spoilers: bool = False,
    db: Session = Depends(get_db),
):
    row = repo.get_episode(db, series_id, season_number, episode_number)
    sid = repo.subject_id(db, episode_id=row.id)
    events = (
        db.query(SeriesReleaseEvent)
        .filter_by(subject_id=sid, is_current=True)
        .filter(SeriesReleaseEvent.state.in_(["CONFIRMED", "OCCURRED"]))
        .limit(20)
        .all()
    )
    return {
        **repo.episode_item(row, spoilers),
        "credits": repo.credits(db, sid),
        "availability": repo.availability(db, sid, country, "EPISODE_ONLY"),
        "release_events": [
            dict(
                id=e.id,
                kind=e.kind,
                country=e.country,
                precision=e.precision,
                year=e.year,
                month=e.month,
                day=e.day,
                scheduled_at=e.scheduled_at,
            )
            for e in events
        ],
    }


def scope_subject(db, series_id, season_number, episode_number):
    repo.get_show(db, series_id)
    if episode_number is not None:
        if season_number is None:
            raise HTTPException(422, "Episode scope requires season_number")
        episode = repo.get_episode(db, series_id, season_number, episode_number)
        return repo.subject_id(db, episode_id=episode.id), "EPISODE_ONLY"
    if season_number is not None:
        season = repo.get_season(db, series_id, season_number)
        return repo.subject_id(db, season_id=season.id), "SEASON_ONLY"
    return repo.subject_id(db, tv_show_id=series_id), "SERIES_ONLY"


@router.get("/series/{series_id}/availability", response_model=Availability)
def availability(
    series_id: int = Path(gt=0),
    country: str = Country,
    season_number: int | None = Query(None, ge=0),
    episode_number: int | None = Query(None, ge=0),
    provider: str | None = Query(None, min_length=1, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"),
    db: Session = Depends(get_db),
):
    sid, coverage = scope_subject(db, series_id, season_number, episode_number)
    return repo.availability(db, sid, country, coverage, provider)


@router.get("/series/{series_id}/availability/history", response_model=Page[dict])
def history(
    series_id: int = Path(gt=0),
    country: str = Country,
    season_number: int | None = Query(None, ge=0),
    episode_number: int | None = Query(None, ge=0),
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
):
    sid, scope = scope_subject(db, series_id, season_number, episode_number)
    binding = repo.binding_for(["history", sid, country])
    query = (
        db.query(SeriesAvailabilityObservation)
        .filter_by(subject_id=sid, country=country)
        .filter(
            db.query(SeriesOfferDecision.id)
            .filter(
                SeriesOfferDecision.observation_id == SeriesAvailabilityObservation.id,
                SeriesOfferDecision.decision == "ACCEPT",
            )
            .exists()
        )
    )
    if cursor:
        key = repo.cursor_decode(cursor, binding)
        if len(key) != 1 or type(key[0]) is not int:
            raise HTTPException(422, "Invalid cursor key")
        query = query.filter(SeriesAvailabilityObservation.id > key[0])
    rows = query.order_by(SeriesAvailabilityObservation.id).limit(limit + 1).all()
    return {
        "items": [
            dict(
                id=r.id,
                provider_id=r.provider_id,
                country=r.country,
                offer_type=r.offer_type,
                state=r.state,
                observed_at=r.observed_at,
                coverage=scope,
            )
            for r in rows[:limit]
        ],
        "next_cursor": (
            repo.cursor_encode([rows[limit - 1].id], binding)
            if len(rows) > limit
            else None
        ),
    }


class SeriesRequestCreate(BaseModel):
    title: str = Field(min_length=2, max_length=500)
    original_language: str = Field(min_length=2, max_length=20)
    is_anime: bool = False
    season_number: int | None = Field(default=1, ge=1, le=100)
    platform: str | None = Field(default=None, max_length=100)
    external_url: str | None = Field(default=None, max_length=1000)
    tmdb_id: int | None = Field(default=None, ge=1, le=2_147_483_647)
    notes: str | None = Field(default=None, max_length=2000)
    requester_email: str | None = Field(default=None, max_length=320)
    whatsapp_phone: str | None = Field(default=None, max_length=50)
    website: str | None = Field(default=None, max_length=100)

    @field_validator("title", "original_language", "platform", "external_url", "notes", "requester_email", "whatsapp_phone", "website", mode="before")
    @classmethod
    def strip_strings(cls, value):
        if isinstance(value, str):
            trimmed = value.strip()
            return trimmed if trimmed != "" else None
        return value

    @field_validator("title")
    @classmethod
    def valid_title(cls, value: str) -> str:
        if len(value.strip()) < 2:
            raise ValueError("Series title must contain at least 2 characters")
        return value.strip()

    @field_validator("requester_email")
    @classmethod
    def valid_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError("A valid email address is required")
        return normalized

    @field_validator("external_url")
    @classmethod
    def valid_external_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.lower().startswith(("http://", "https://")):
            raise ValueError("External link must start with http:// or https://")
        return value

    @model_validator(mode="after")
    def normalize_language_and_anime(self):
        from app.services.series_requests import normalize_series_language

        lang_code, coerced_anime = normalize_series_language(
            self.original_language, is_anime=self.is_anime
        )
        self.original_language = lang_code
        self.is_anime = bool(self.is_anime or coerced_anime)
        return self


def _handle_series_request_create(
    payload: SeriesRequestCreate,
    request: Request,
    response: Response,
    db: Session,
) -> dict:
    from datetime import date as date_type, datetime, timezone
    from app.core.user_auth import USER_COOKIE, _session_identity
    from app.models.community_rating import User
    from app.models.operations import SeriesRequest
    from app.services.languages import normalize_language_code
    from app.services.request_discord import RequestDiscordService
    from app.services.series_deep_search import SeriesDeepSearchService
    from app.services.series_requests import (
        OPEN_SERIES_REQUEST_STATUSES,
        SeriesRequestEmailService,
        extract_ids_from_external_url,
        find_existing_public_series,
        normalize_series_language,
        normalize_series_title,
        notify_new_series_request,
        serialize_public_series_request,
    )

    response.headers["Cache-Control"] = "no-store, private"

    if payload.website:
        raise HTTPException(422, "Submission rejected as spam")

    rate_limit(request, "series-request", 5, 3600)

    lang_code, coerced_anime = normalize_series_language(
        payload.original_language, is_anime=payload.is_anime
    )
    is_anime = bool(payload.is_anime or coerced_anime)

    norm_title = normalize_series_title(payload.title)
    if len(norm_title) < 2:
        raise HTTPException(422, "Series title must contain at least 2 characters")

    rate_limit(
        request,
        "series-request-title",
        8,
        3600,
        identity=f"{norm_title}:{payload.season_number or 0}",
    )

    # Optional authenticated user capture (never required)
    user_id: int | None = None
    session_email: str | None = None
    try:
        token = request.cookies.get(USER_COOKIE)
        identity = _session_identity(token)
        if identity:
            uid, ver = identity
            user = db.get(User, uid)
            if user and user.is_active and (user.session_version or 0) == ver:
                user_id = user.id
                session_email = user.email
    except Exception:
        user_id = None

    effective_email = payload.requester_email or session_email
    if effective_email:
        rate_limit(request, "series-request-email-hour", 8, 3600, identity=effective_email)
        rate_limit(request, "series-request-email-day", 20, 86400, identity=effective_email)

    parsed_tmdb_id, parsed_imdb_id = extract_ids_from_external_url(payload.external_url)
    effective_tmdb_id = payload.tmdb_id or parsed_tmdb_id
    if effective_tmdb_id is not None:
        rate_limit(
            request,
            "series-request-id",
            8,
            3600,
            identity=effective_tmdb_id,
        )

    # 1. Check live catalog first
    existing_show, season_live = find_existing_public_series(
        db,
        normalized_title=norm_title,
        tmdb_id=effective_tmdb_id,
        season_number=payload.season_number,
    )
    if existing_show is not None and season_live:
        response.status_code = 200
        return {
            "already_exists": True,
            "duplicate": False,
            "detail": f"{existing_show.name} is already available on OTTTracker.",
            "series": {
                "id": existing_show.id,
                "tmdb_id": existing_show.tmdb_id,
                "name": existing_show.name,
                "original_language": existing_show.original_language,
                "poster_path": existing_show.poster_path,
                "number_of_seasons": existing_show.number_of_seasons,
                "url": f"/series/{existing_show.id}",
            },
        }

    # 2. Check open series_requests for duplicate (same normalized title + season, or tmdb_id + season)
    season_filter = (
        SeriesRequest.season_number.is_(None)
        if payload.season_number is None
        else SeriesRequest.season_number == payload.season_number
    )
    match_clauses = [SeriesRequest.normalized_title == norm_title]
    if effective_tmdb_id is not None:
        match_clauses.append(SeriesRequest.tmdb_id == effective_tmdb_id)

    duplicate = (
        db.query(SeriesRequest)
        .filter(
            SeriesRequest.status.in_(OPEN_SERIES_REQUEST_STATUSES),
            season_filter,
            or_(*match_clauses),
        )
        .order_by(SeriesRequest.created_at.asc())
        .first()
    )
    if duplicate is not None:
        duplicate.request_count = (duplicate.request_count or 1) + 1
        if not duplicate.platform and payload.platform:
            duplicate.platform = payload.platform
        if not duplicate.external_url and payload.external_url:
            duplicate.external_url = payload.external_url
        if not duplicate.tmdb_id and effective_tmdb_id:
            duplicate.tmdb_id = effective_tmdb_id
        if not duplicate.imdb_id and parsed_imdb_id:
            duplicate.imdb_id = parsed_imdb_id
        db.commit()
        db.refresh(duplicate)
        response.status_code = 200
        return serialize_public_series_request(duplicate) | {
            "duplicate": True,
            "already_exists": False,
            "detail": (
                f"A request for {duplicate.title}"
                f"{f' (Season {duplicate.season_number})' if duplicate.season_number else ''} "
                f"is already pending review. We added your vote (total: {duplicate.request_count})."
            ),
        }

    # 3. Optional best-effort TMDB TV verification snapshot
    snapshot: dict = {}
    verified_first_air_date = None
    verified_at = None
    if effective_tmdb_id is not None and SeriesDeepSearchService.configured():
        try:
            snapshot = SeriesDeepSearchService(db).verify_series(effective_tmdb_id)
            verified_at = datetime.now(timezone.utc)
            if snapshot.get("first_air_date"):
                try:
                    verified_first_air_date = date_type.fromisoformat(snapshot["first_air_date"])
                except (TypeError, ValueError):
                    verified_first_air_date = None
        except Exception:
            snapshot = {}

    resolved_platform = payload.platform or snapshot.get("suggested_platform")
    resolved_imdb_id = parsed_imdb_id or snapshot.get("imdb_id")
    verified_lang = normalize_language_code(snapshot.get("original_language")) if snapshot else None

    # 4. Create new SeriesRequest
    item = SeriesRequest(
        request_id=f"SREQ-{secrets.token_hex(5).upper()}",
        title=payload.title,
        normalized_title=norm_title,
        original_language=lang_code,
        is_anime=bool(is_anime or snapshot.get("is_anime")),
        season_number=payload.season_number,
        platform=resolved_platform,
        external_url=payload.external_url,
        tmdb_id=effective_tmdb_id or (existing_show.tmdb_id if existing_show else None),
        imdb_id=resolved_imdb_id,
        notes=payload.notes,
        requester_email=effective_email,
        whatsapp_phone=payload.whatsapp_phone,
        user_id=user_id,
        request_count=1,
        status="pending",
        verified_title=snapshot.get("verified_title") or payload.title,
        original_title=snapshot.get("original_title"),
        verified_first_air_date=verified_first_air_date,
        verified_original_language=verified_lang or lang_code,
        verified_language_name=snapshot.get("language_name"),
        poster_path=snapshot.get("poster_path") or (existing_show.poster_path if existing_show else None),
        backdrop_path=snapshot.get("backdrop_path"),
        verified_overview=snapshot.get("overview"),
        verified_genres=snapshot.get("genres") or None,
        verified_status=snapshot.get("status"),
        number_of_seasons=snapshot.get("number_of_seasons"),
        verified_at=verified_at,
        series_existed_at_submission=bool(existing_show),
    )
    db.add(item)
    db.commit()
    db.refresh(item)

    email_svc = SeriesRequestEmailService(db)
    email_result = email_svc.send(item, "confirmation", respect_cooldown=False)
    admin_email_result = email_svc.send(item, "admin_notification", respect_cooldown=False)
    notify_new_series_request(db, item)
    discord_delivery = RequestDiscordService(db).schedule_submission(item)

    try:
        from app.workers.celery_app import celery_app

        celery_app.send_task("series.fulfill_request", args=[item.request_id], ignore_result=True)
    except Exception:
        pass

    response.status_code = 201
    return serialize_public_series_request(item) | {
        "confirmation_email_status": email_result["status"],
        "admin_notification_email_status": admin_email_result["status"],
        "discord_status": discord_delivery.status,
        "duplicate": False,
        "already_exists": False,
    }


@router.post("/series/requests", status_code=201)
def create_series_request(
    payload: SeriesRequestCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    return _handle_series_request_create(payload, request, response, db)


@router.post("/series-requests", status_code=201)
def create_series_request_alias(
    payload: SeriesRequestCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    return _handle_series_request_create(payload, request, response, db)


class SeriesDeepSearchRequest(BaseModel):
    q: str = Field(min_length=1, max_length=200)
    language: str | None = Field(default=None, max_length=32)
    year: int | None = Field(default=None, ge=1870, le=2200)
    page: int = Field(default=1, ge=1, le=50)


@router.post("/series/deep-search")
def series_deep_search(
    payload: SeriesDeepSearchRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    import httpx
    from app.services.series_deep_search import SeriesDeepSearchService
    from app.services.tmdb.client import TMDbRequestError

    response.headers["Cache-Control"] = "no-store, private"
    rate_limit(request, "series-deep-search", 60, 60)

    query = payload.q.strip()
    if not query:
        raise HTTPException(422, "Search query is required")

    try:
        return SeriesDeepSearchService(db).search_series(
            query,
            language=payload.language,
            year=payload.year,
            page=payload.page,
        )
    except HTTPException:
        raise
    except TMDbRequestError as exc:
        if exc.status_code == 404:
            raise HTTPException(404, "Live series record not found") from exc
        raise HTTPException(503, "Live series search is temporarily unavailable; try again shortly") from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 404:
            raise HTTPException(404, "Live series record not found") from exc
        if status == 429:
            raise HTTPException(503, "Live series search is temporarily unavailable; try again shortly") from exc
        raise HTTPException(502, "Live series search is temporarily unavailable") from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        if "not configured" in str(exc):
            raise HTTPException(503, "Live series search is not configured") from exc
        raise HTTPException(502, "Live series search is temporarily unavailable") from exc
    except Exception as exc:
        raise HTTPException(502, "Live series search is temporarily unavailable") from exc
