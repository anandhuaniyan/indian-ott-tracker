"""Public series projections, deterministic filter-bound keyset pagination."""

import base64
import hashlib
import json
import unicodedata
from datetime import date

from fastapi import HTTPException
from sqlalchemy import and_, case, func, or_, select

from app.models.tv_show import TVShow
from app.models.genre import Genre
from app.models.movie_metadata import Person
from app.models.series import (
    SeriesAlias,
    SeriesClassification,
    SeriesContentPolicy,
    SeriesCredit,
    SeriesEpisode,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesSeason,
    SeriesSubject,
)


def fold(value):
    return " ".join(unicodedata.normalize("NFKC", value or "").casefold().split())


def cursor_encode(key, binding):
    return (
        base64.urlsafe_b64encode(
            json.dumps(
                {"v": 1, "key": key, "binding": binding}, separators=(",", ":")
            ).encode()
        )
        .decode()
        .rstrip("=")
    )


def cursor_decode(value, binding):
    try:
        if len(value) > 2048:
            raise ValueError()
        data = json.loads(base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)))
        if (
            data["v"] != 1
            or data["binding"] != binding
            or not isinstance(data["key"], list)
        ):
            raise ValueError()
        return data["key"]
    except (ValueError, TypeError, KeyError, UnicodeError):
        raise HTTPException(422, "Invalid or mismatched cursor") from None


def binding_for(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, default=str).encode()
    ).hexdigest()


def public_query(db):
    return (
        db.query(TVShow)
        .join(SeriesContentPolicy, SeriesContentPolicy.tv_show_id == TVShow.id)
        .filter(SeriesContentPolicy.visibility == "PUBLIC", TVShow.adult.is_(False))
    )


def get_show(db, show_id):
    show = public_query(db).filter(TVShow.id == show_id).first()
    if show is None:
        raise HTTPException(404, "Series not found")
    return show


def get_season(db, show_id, number):
    get_show(db, show_id)
    row = (
        db.query(SeriesSeason)
        .filter_by(tv_show_id=show_id, season_number=number, visibility="PUBLIC")
        .first()
    )
    if row is None:
        raise HTTPException(404, "Season not found")
    return row


def get_episode(db, show_id, season_number, episode_number):
    season = get_season(db, show_id, season_number)
    row = (
        db.query(SeriesEpisode)
        .filter_by(
            season_id=season.id, episode_number=episode_number, visibility="PUBLIC"
        )
        .first()
    )
    if row is None:
        raise HTTPException(404, "Episode not found")
    return row


def subject_id(db, **scope):
    return db.query(SeriesSubject.id).filter_by(**scope).scalar()


def summary(show, classifications=()):
    confirmed = [x for x in classifications if x.review_state == "CONFIRMED"]
    return dict(
        id=show.id,
        kind="series",
        name=show.name,
        original_name=show.original_name,
        canonical_path=f"/series/{show.id}",
        original_language=show.original_language,
        status=show.status,
        poster_path=show.poster_path,
        backdrop_path=show.backdrop_path,
        air_date={
            "value": show.first_air_date,
            "precision": "DAY" if show.first_air_date else "UNKNOWN",
        },
        classification={
            "anime": next(
                (x.value for x in confirmed if x.scheme == "anime"), "UNKNOWN"
            ),
            "distribution": sorted(
                {x.value for x in confirmed if x.scheme == "distribution"}
            ),
        },
    )


def catalogue(
    db,
    *,
    q="",
    country="IN",
    language=None,
    genre=None,
    provider=None,
    distribution=None,
    classification=None,
    status=None,
    availability_status=None,
    year=None,
    min_rating=None,
    certification=None,
    actor=None,
    creator=None,
    writer=None,
    network=None,
    date_from=None,
    date_to=None,
    sort="relevance",
    cursor=None,
    limit=24,
):
    from app.services.discovery_availability import normalize_status, normalize_country, series_status
    availability_status=normalize_status(availability_status)
    country=normalize_country(country)
    if provider:provider=provider.strip().lower()
    # Day-bound projection makes time-sensitive cursors fail closed next day.
    from datetime import datetime, timezone
    as_of=datetime.now(timezone.utc)
    filters = locals().copy()
    filter_keys = (
        'q', 'country', 'language', 'genre', 'provider', 'distribution',
        'classification', 'status', 'availability_status', 'year', 'min_rating',
        'certification', 'actor', 'creator', 'writer', 'network', 'date_from',
        'date_to', 'sort', 'limit', 'cursor', 'db'
    )
    filters = {key: filters[key] for key in filter_keys if key in filters}
    evidence_scoped = bool(availability_status or provider)
    if not availability_status:filters.pop('availability_status',None)
    if evidence_scoped:
        filters['availability_day']=as_of.date().isoformat()
        filters['availability_projection']='tv-evidence-v2'
    filters.pop("db", None)
    filters.pop("cursor", None)
    filters.pop("limit", None)
    binding = binding_for(filters)
    if cursor and evidence_scoped:
        scoped_key=cursor_decode(cursor,binding)
        try:
            if len(scoped_key)!=3:raise ValueError()
            snapshot=datetime.fromisoformat(scoped_key[2])
            if snapshot.tzinfo is None or snapshot>as_of or snapshot.date()!=as_of.date():raise ValueError()
            as_of=snapshot
        except (ValueError,TypeError):raise HTTPException(422,'Invalid availability snapshot') from None
    query = public_query(db)
    term = fold(q)
    # Bound LIKE input as literal text, never let user wildcard syntax expand the search.
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"
    canonical = func.lower(TVShow.name)
    original = func.lower(func.coalesce(TVShow.original_name, ""))
    aliases = (
        select(SeriesAlias.id)
        .join(SeriesSubject, SeriesSubject.id == SeriesAlias.subject_id)
        .where(
            SeriesSubject.tv_show_id == TVShow.id,
            SeriesAlias.normalized_title.like(pattern, escape="\\"),
        )
        .exists()
    )
    rank = (
        case(
            (canonical == term, 0),
            (original == term, 1),
            (canonical.like(escaped + "%", escape="\\"), 2),
            else_=3,
        )
        if term
        else case((TVShow.id > 0, 0), else_=0)
    )
    credits_match = (
        select(SeriesCredit.id)
        .join(SeriesSubject, SeriesSubject.id == SeriesCredit.subject_id)
        .join(Person, Person.id == SeriesCredit.person_id)
        .where(
            SeriesSubject.tv_show_id == TVShow.id,
            Person.name.ilike(pattern),
        )
        .exists()
    )
    if term:
        query = query.filter(
            or_(
                canonical.like(pattern, escape="\\"),
                original.like(pattern, escape="\\"),
                aliases,
                credits_match,
            )
        )
    if language:
        norm_lang = language.strip().lower()
        if norm_lang in ("indian", "india", "in"):
            from app.services.languages import INDIAN_ORIGINAL_LANGUAGE_CODES

            query = query.filter(
                TVShow.original_language.in_(INDIAN_ORIGINAL_LANGUAGE_CODES)
            )
        elif norm_lang not in ("all", ""):
            query = query.filter(func.lower(TVShow.original_language) == norm_lang)
    if genre:
        norm_genre = genre.strip().lower()
        if norm_genre in ("sci-fi-fantasy", "scififantasy"):
            query = query.filter(TVShow.genres.any(Genre.slug.in_(["science-fiction", "fantasy"])))
        elif norm_genre in ("action-adventure", "actionadventure"):
            query = query.filter(TVShow.genres.any(Genre.slug.in_(["action", "adventure"])))
        else:
            query = query.filter(
                TVShow.genres.any(
                    or_(
                        func.lower(Genre.slug) == norm_genre,
                        func.lower(Genre.name) == norm_genre,
                    )
                )
            )
    if status:
        norm_status = status.strip().lower()
        if norm_status in ("upcoming", "in production", "in_production", "planned"):
            query = query.filter(TVShow.status.in_(["In Production", "Planned", "Upcoming"]))
        elif norm_status in ("returning", "returning series", "returning_series"):
            query = query.filter(TVShow.status == "Returning Series")
        elif norm_status in ("ended", "end"):
            query = query.filter(TVShow.status == "Ended")
        elif norm_status in ("canceled", "cancelled"):
            query = query.filter(TVShow.status.in_(["Canceled", "Cancelled"]))
        else:
            query = query.filter(func.lower(TVShow.status) == norm_status)
    if year:
        try:
            year_int = int(year)
            query = query.filter(
                TVShow.first_air_date >= date(year_int, 1, 1),
                TVShow.first_air_date <= date(year_int, 12, 31),
            )
        except (ValueError, TypeError):
            pass
    if min_rating is not None:
        query = query.filter(TVShow.vote_average >= float(min_rating))
    if certification:
        term_cert = f"%{certification.strip()}%"
        query = query.filter(
            select(SeriesClassification.id)
            .where(
                SeriesClassification.tv_show_id == TVShow.id,
                SeriesClassification.scheme == "certification",
                SeriesClassification.value.ilike(term_cert),
            )
            .exists()
        )
    if actor:
        term_act = f"%{actor.strip()}%"
        query = query.filter(
            select(SeriesCredit.id)
            .join(SeriesSubject, SeriesSubject.id == SeriesCredit.subject_id)
            .join(Person, Person.id == SeriesCredit.person_id)
            .where(
                SeriesSubject.tv_show_id == TVShow.id,
                SeriesCredit.credit_type == "cast",
                Person.name.ilike(term_act),
            )
            .exists()
        )
    if creator:
        term_cr = f"%{creator.strip()}%"
        query = query.filter(
            select(SeriesCredit.id)
            .join(SeriesSubject, SeriesSubject.id == SeriesCredit.subject_id)
            .join(Person, Person.id == SeriesCredit.person_id)
            .where(
                SeriesSubject.tv_show_id == TVShow.id,
                or_(
                    SeriesCredit.job.ilike("%creator%"),
                    SeriesCredit.job.ilike("%director%"),
                    SeriesCredit.department.ilike("%directing%"),
                ),
                Person.name.ilike(term_cr),
            )
            .exists()
        )
    if writer:
        term_wr = f"%{writer.strip()}%"
        query = query.filter(
            select(SeriesCredit.id)
            .join(SeriesSubject, SeriesSubject.id == SeriesCredit.subject_id)
            .join(Person, Person.id == SeriesCredit.person_id)
            .where(
                SeriesSubject.tv_show_id == TVShow.id,
                or_(
                    SeriesCredit.job.ilike("%writer%"),
                    SeriesCredit.department.ilike("%writing%"),
                ),
                Person.name.ilike(term_wr),
            )
            .exists()
        )
    if network:
        from app.models.movie_metadata import ProductionCompany
        from app.models.series import SeriesProductionCompany
        term_net = f"%{network.strip()}%"
        query = query.filter(
            select(SeriesProductionCompany.tv_show_id)
            .join(
                ProductionCompany,
                ProductionCompany.id == SeriesProductionCompany.production_company_id,
            )
            .where(
                SeriesProductionCompany.tv_show_id == TVShow.id,
                ProductionCompany.name.ilike(term_net),
            )
            .exists()
        )
    if date_from:
        d_from = date.fromisoformat(date_from) if isinstance(date_from, str) else date_from
        query = query.filter(TVShow.first_air_date >= d_from)
    if date_to:
        d_to = date.fromisoformat(date_to) if isinstance(date_to, str) else date_to
        query = query.filter(TVShow.first_air_date <= d_to)
    for scheme, value in (("anime", classification), ("distribution", distribution)):
        if value:
            query = query.filter(
                select(SeriesClassification.id)
                .where(
                    SeriesClassification.tv_show_id == TVShow.id,
                    SeriesClassification.scheme == scheme,
                    SeriesClassification.value == value,
                    SeriesClassification.review_state == "CONFIRMED",
                )
                .exists()
            )
    if availability_status:
        query=query.filter(series_status(country,provider,as_of)==availability_status)
    if provider and not availability_status:
        query = query.filter(series_status(country, provider, as_of) == 'available_now')
    descending = sort in ("latest", "recent", "highest-rated", "rating", "popularity", "popular")
    if sort in ("name", "name-asc", "a-z"):
        order_expr = func.lower(TVShow.name)
    elif sort in ("latest", "recent"):
        order_expr = func.coalesce(TVShow.first_air_date, date(1900, 1, 1))
    elif sort in ("highest-rated", "rating"):
        order_expr = func.coalesce(TVShow.vote_average, 0.0)
    elif sort in ("popularity", "popular"):
        order_expr = func.coalesce(TVShow.popularity, 0.0)
    else:
        order_expr = rank
    order_by = [order_expr.desc(), TVShow.id.desc()] if descending else [order_expr.asc(), TVShow.id.asc()]
    if cursor:
        key = cursor_decode(cursor, binding)
        if evidence_scoped:key=key[:2]
        if (
            len(key) != 2
            or type(key[1]) is not int
            or (sort == "relevance" and type(key[0]) is not int)
            or (sort in ("name", "name-asc", "a-z") and not isinstance(key[0], str))
        ):
            raise HTTPException(422, "Invalid cursor key")
        cursor_val = key[0]
        if sort in ("latest", "recent") and isinstance(cursor_val, str):
            try:
                cursor_val = date.fromisoformat(cursor_val)
            except ValueError:
                pass
        if descending:
            query = query.filter(
                or_(order_expr < cursor_val, and_(order_expr == cursor_val, TVShow.id < key[1]))
            )
        else:
            query = query.filter(
                or_(order_expr > cursor_val, and_(order_expr == cursor_val, TVShow.id > key[1]))
            )
    rows = (
        query.add_columns(order_expr.label("page_order"))
        .order_by(*order_by)
        .limit(limit + 1)
        .all()
    )
    ids = [show.id for show, _ in rows[:limit]]
    classifications = (
        db.query(SeriesClassification)
        .filter(SeriesClassification.tv_show_id.in_(ids))
        .all()
        if ids
        else []
    )
    grouped = {}
    for item in classifications:
        grouped.setdefault(item.tv_show_id, []).append(item)
    if len(rows) > limit:
        c_val = rows[limit - 1][1]
        if isinstance(c_val, (date, datetime)):
            c_val = c_val.isoformat()
        next_cursor = cursor_encode(
            [c_val, rows[limit - 1][0].id] + ([as_of.isoformat()] if evidence_scoped else []),
            binding,
        )
    else:
        next_cursor = None
    return {
        "items": [summary(show, grouped.get(show.id, [])) for show, _ in rows[:limit]],
        "next_cursor": next_cursor,
    }


def hierarchy_page(
    db, model, parent_filter, number_field, scope, limit, cursor, render
):
    query = db.query(model).filter(parent_filter, model.visibility == "PUBLIC")
    binding = binding_for(scope)
    if cursor:
        key = cursor_decode(cursor, binding)
        if len(key) != 2 or any(type(x) is not int for x in key):
            raise HTTPException(422, "Invalid cursor key")
        query = query.filter(
            or_(number_field > key[0], and_(number_field == key[0], model.id > key[1]))
        )
    rows = query.order_by(number_field, model.id).limit(limit + 1).all()
    items = render(rows[:limit])
    return {
        "items": items,
        "next_cursor": (
            cursor_encode(
                [getattr(rows[limit - 1], number_field.key), rows[limit - 1].id],
                binding,
            )
            if len(rows) > limit
            else None
        ),
    }


def season_items(db, rows):
    ids = [r.id for r in rows]
    counts = (
        dict(
            db.query(SeriesEpisode.season_id, func.count())
            .filter(
                SeriesEpisode.season_id.in_(ids), SeriesEpisode.visibility == "PUBLIC"
            )
            .group_by(SeriesEpisode.season_id)
            .all()
        )
        if ids
        else {}
    )
    return [
        dict(
            id=r.id,
            season_number=r.season_number,
            name=r.name,
            air_date=r.air_date,
            episode_count_reported=r.episode_count,
            episode_count_stored=counts.get(r.id, 0),
            completeness=r.ingestion_state,
        )
        for r in rows
    ]


def episode_item(row, spoilers=False):
    return dict(
        id=row.id,
        episode_number=row.episode_number,
        name=row.name,
        air_date=row.air_date,
        runtime_minutes=row.runtime_minutes,
        overview=row.overview if spoilers else None,
    )


def availability(db, sid, country, coverage, provider=None):
    from datetime import datetime, timezone
    from app.models.ott_platform import OttPlatform
    from app.models.series import SeriesAvailabilityObservation
    from app.services.series_projection import offer_status, subject_status

    now = datetime.now(timezone.utc)
    status = db.query(subject_status(SeriesSubject.id == sid, country, provider, now)).scalar() if sid else 'unknown'
    rows = (db.query(SeriesOffer, OttPlatform, SeriesOfferDecision, offer_status(now))
        .join(OttPlatform, OttPlatform.id == SeriesOffer.provider_id)
        .outerjoin(SeriesOfferDecision, SeriesOfferDecision.id == SeriesOffer.decision_id)
        .outerjoin(SeriesAvailabilityObservation, SeriesAvailabilityObservation.id == SeriesOfferDecision.observation_id)
        .filter(SeriesOffer.subject_id == sid, SeriesOffer.country == country,
                *([OttPlatform.slug == provider] if provider else []))
        .order_by(SeriesOffer.id).limit(50).all() if sid else [])
    offers = [dict(
        id=o.id, provider={"id": p.id, "name": p.name, "slug": p.slug},
        offer_type=o.offer_type,
        state='PRESENT' if projected == 'available_now' and status != 'unknown' else 'ABSENT' if projected == 'absent' else 'UNKNOWN',
        availability_status='unknown' if status == 'unknown' else 'unknown' if projected == 'absent' else projected,
        recorded_state=o.state, checked_at=o.checked_at, link_kind=o.link_kind,
        watch_url=o.watch_url if projected == 'available_now' and status != 'unknown' else None,
        confidence={"identity": d.identity_confidence if d else 0,
                    "platform": d.platform_confidence if d else 0,
                    "date": d.date_confidence if d else 0},
    ) for o, p, d, projected in rows]
    return dict(country=country, coverage=coverage, offers=offers,
        availability_status=status,
        state='PRESENT' if status == 'available_now' else 'UNKNOWN',
        checked_at=max((o.checked_at for o, _, _, _ in rows), default=None))


def credits(db, sid):
    return (
        [
            dict(
                person_id=p.id,
                name=p.name,
                credit_type=c.credit_type,
                character=c.character,
                job=c.job,
            )
            for c, p in db.query(SeriesCredit, Person)
            .join(Person, Person.id == SeriesCredit.person_id)
            .filter(SeriesCredit.subject_id == sid)
            .order_by(SeriesCredit.ordering, SeriesCredit.id)
            .limit(30)
            .all()
        ]
        if sid
        else []
    )
