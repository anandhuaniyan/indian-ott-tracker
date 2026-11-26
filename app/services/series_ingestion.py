"""Explicit, bounded TV ingestion. No schedule, live import or media download on import.

Fetch outside database transactions. A production caller must provide a shared source
quota callback and approved rights; there is deliberately no automatic movie-worker hook.
"""

import hashlib
import json
from datetime import date, datetime, timezone

from sqlalchemy import select, text

from app.config.settings import settings
from app.models.movie_metadata import Person
from app.models.tv_show import TVShow
from app.models.series import (
    SeriesAlias,
    SeriesContentPolicy,
    SeriesCredit,
    SeriesEpisode,
    SeriesExternalId,
    SeriesImage,
    SeriesIngestRun,
    SeriesReleaseEvent,
    SeriesSeason,
    SeriesSourceAssertion,
    SeriesSubject,
)
from app.repositories.series_repository import fold


def valid_date(value):
    if value in (None, ""):
        return None
    return date.fromisoformat(value)


def fetch_bundle(
    client,
    tmdb_id,
    *,
    rights_reference,
    reserve_quota,
    season_numbers=(),
    max_requests=8,
    discover_seasons=False,
    season_offset=0,
    max_seasons=2,
    availability=False,
):
    if not settings.SERIES_INGESTION_ENABLED or not rights_reference:
        raise ValueError(
            "Series ingestion and licensed source access must be explicitly approved"
        )
    if type(tmdb_id) is not int or tmdb_id <= 0:
        raise ValueError("A TMDB TV identifier is required")
    numbers = sorted(set(season_numbers))
    if (
        any(type(n) is not int or n < 0 for n in numbers)
        or not 1 <= max_requests <= 20
        or len(numbers) + 1 > max_requests
    ):
        raise ValueError("Bounded season request budget exceeded")
    if not callable(reserve_quota):
        raise ValueError("A shared source quota admission callback is required")
    if type(season_offset) is not int or season_offset < 0 or not 0 <= max_seasons <= 6:
        raise ValueError("Invalid season discovery window")
    if availability and (
        not settings.SERIES_AVAILABILITY_ENABLED
        or not settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
    ):
        raise ValueError("Availability sourcing is not approved")
    reserve_quota()
    show = client.get(
        f"/tv/{tmdb_id}",
        append_to_response="credits,images,alternative_titles,external_ids",
    )
    if show.get("id") != tmdb_id:
        raise ValueError("Source series identity mismatch")
    if discover_seasons:
        available = sorted(
            {
                s["season_number"]
                for s in show.get("seasons", [])
                if type(s.get("season_number")) is int and s["season_number"] >= 0
            }
        )
        numbers = available[season_offset : season_offset + max_seasons]
    if 1 + len(numbers) * (2 if availability else 1) + int(availability) > max_requests:
        raise ValueError("Bounded source request budget exceeded")
    seasons = []
    provider_payloads = []
    if availability:
        reserve_quota()
        provider_payloads.append(
            {
                "season_number": None,
                "payload": client.get(f"/tv/{tmdb_id}/watch/providers"),
            }
        )
    for number in numbers:
        reserve_quota()
        item = client.get(
            f"/tv/{tmdb_id}/season/{number}",
            append_to_response="credits,images,external_ids",
        )
        if item.get("season_number") != number:
            raise ValueError("Source season identity mismatch")
        seasons.append(item)
        if availability:
            reserve_quota()
            provider_payloads.append(
                {
                    "season_number": number,
                    "payload": client.get(
                        f"/tv/{tmdb_id}/season/{number}/watch/providers"
                    ),
                }
            )
    return {
        "show": show,
        "seasons": seasons,
        "rights_reference": rights_reference,
        "providers": provider_payloads,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "next_season_offset": (
            season_offset + len(numbers) if discover_seasons else None
        ),
        "season_scan_complete": (
            (season_offset + len(numbers) >= len(available))
            if discover_seasons
            else False
        ),
    }


def subject(db, **scope):
    row = db.query(SeriesSubject).filter_by(**scope).one_or_none()
    if row is None:
        row = SeriesSubject(**scope)
        db.add(row)
        db.flush()
    return row


def external_id(db, sid, provider, value, url):
    if value is None:
        return
    value = str(value)
    existing = (
        db.query(SeriesExternalId)
        .filter_by(provider=provider, external_id=value)
        .one_or_none()
    )
    if existing and existing.subject_id != sid:
        raise ValueError("Source identity moved; manual reconciliation required")
    owned = (
        db.query(SeriesExternalId)
        .filter_by(subject_id=sid, provider=provider)
        .one_or_none()
    )
    if owned and owned.external_id != value:
        raise ValueError("Source identity changed; manual reconciliation required")
    if not existing:
        db.add(
            SeriesExternalId(
                subject_id=sid,
                provider=provider,
                external_id=value,
                source_url=url,
                verification_state="SOURCE_REPORTED",
            )
        )


def apply_bundle(db, bundle, *, idempotency_key):
    """Caller owns commit/rollback. Writes only explicit series/new-person records.

    Published series are not overwritten; new metadata is staged as assertions.
    Identical run keys replay only identical payloads. No provider availability is inferred.
    """
    if not settings.SERIES_INGESTION_ENABLED or not bundle.get("rights_reference"):
        raise ValueError("Series ingestion and source rights are not enabled")
    if not 1 <= len(idempotency_key) <= 128:
        raise ValueError("Invalid idempotency key")
    payload = json.dumps(
        bundle, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    )
    if len(payload.encode()) > 2_000_000:
        raise ValueError("Metadata bundle too large")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    # Metadata writes are bounded and network-free here. Serialize initial IDs
    # as well as existing rows across workers; uniqueness is the final guard.
    if db.bind.dialect.name == "postgresql":
        db.execute(text("SELECT pg_advisory_xact_lock(73420401)"))
    existing = (
        db.query(SeriesIngestRun)
        .filter_by(idempotency_key=idempotency_key)
        .one_or_none()
    )
    if existing:
        if (existing.checkpoint or {}).get(
            "digest"
        ) != digest or existing.status != "COMPLETE":
            raise ValueError("Idempotency conflict")
        return existing
    data = bundle["show"]
    if (
        type(data.get("id")) is not int
        or data["id"] <= 0
        or not isinstance(data.get("name"), str)
        or not data["name"].strip()
    ):
        raise ValueError("Invalid TMDB TV payload")
    seasons = bundle.get("seasons", [])
    if len(seasons) > 19 or sum(len(s.get("episodes", [])) for s in seasons) > 1000:
        raise ValueError("Bounded season/episode budget exceeded")
    season_keys = [s.get("season_number") for s in seasons]
    if len(season_keys) != len(set(season_keys)):
        raise ValueError("Duplicate source season numbering")
    for season in seasons:
        episode_keys = [e.get("episode_number") for e in season.get("episodes", [])]
        if len(episode_keys) != len(set(episode_keys)):
            raise ValueError("Duplicate source episode numbering")
    run = SeriesIngestRun(
        source="tmdb_tv",
        job_kind="metadata",
        idempotency_key=idempotency_key,
        status="RUNNING",
        checkpoint={"digest": digest},
    )
    db.add(run)
    db.flush()
    show = db.execute(
        select(TVShow).filter_by(tmdb_id=data["id"]).with_for_update()
    ).scalar_one_or_none()
    new_show = show is None
    if new_show:
        show = TVShow(
            tmdb_id=data["id"],
            name=data["name"],
            original_name=data.get("original_name"),
            overview=data.get("overview"),
            first_air_date=valid_date(data.get("first_air_date")),
            last_air_date=valid_date(data.get("last_air_date")),
            poster_path=data.get("poster_path"),
            backdrop_path=data.get("backdrop_path"),
            original_language=data.get("original_language"),
            status=data.get("status"),
            adult=data.get("adult") is True,
            number_of_seasons=data.get("number_of_seasons"),
            number_of_episodes=data.get("number_of_episodes"),
        )
        db.add(show)
        db.flush()
    policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=show.id).one_or_none()
    if policy is None:
        db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="DRAFT"))
    now = datetime.now(timezone.utc)
    if bundle.get("observed_at"):
        observed = datetime.fromisoformat(bundle["observed_at"])
        if observed.tzinfo is None or observed > now:
            raise ValueError("Invalid source observation time")
        now = observed
    from app.services.series_metadata import (
        enrich_scope,
        enrich_taxonomy,
        ingest_providers,
    )

    def record(obj, sid, namespace, url, date_kind=None):
        assertion = SeriesSourceAssertion(
            subject_id=sid,
            source="tmdb_tv",
            source_url=url,
            external_key=f"{namespace}:{obj.get('id')}",
            field_name="metadata",
            value={
                k: obj[k]
                for k in (
                    "id",
                    "name",
                    "original_name",
                    "overview",
                    "air_date",
                    "first_air_date",
                    "last_air_date",
                    "status",
                    "languages",
                    "origin_country",
                    "genres",
                    "number_of_seasons",
                    "number_of_episodes",
                    "runtime",
                    "next_episode_to_air",
                    "last_episode_to_air",
                    "seasons",
                    "spoken_languages",
                    "production_countries",
                    "external_ids",
                )
                if k in obj
            },
            observed_at=now,
            confidence=0,
            verification_state="SOURCE_REPORTED",
            ingest_run_id=run.id,
            payload_digest=digest,
        )
        db.add(assertion)
        db.flush()
        external_id(db, sid, namespace, obj.get("id"), url)
        air = valid_date(
            obj.get("air_date")
            if date_kind != "SERIES_PREMIERE"
            else obj.get("first_air_date")
        )
        if air and date_kind:
            key = f"tmdb:{date_kind}"
            # Imported source dates are staged, not confirmed calendar claims.
            if (
                not db.query(SeriesReleaseEvent.id)
                .filter_by(subject_id=sid, event_key=key, is_current=True)
                .first()
            ):
                db.add(
                    SeriesReleaseEvent(
                        subject_id=sid,
                        event_key=key,
                        kind=date_kind,
                        country="ZZ",
                        year=air.year,
                        month=air.month,
                        day=air.day,
                        precision="DAY",
                        state="ANNOUNCED",
                        accepted_assertion_id=assertion.id,
                    )
                )
        for image_type, key in (
            ("poster", "poster_path"),
            ("backdrop", "backdrop_path"),
            ("still", "still_path"),
        ):
            image_path = obj.get(key)
            if image_path:
                if (
                    not isinstance(image_path, str)
                    or not image_path.startswith("/")
                    or any(c in image_path for c in ("?", "#", "..", "\\"))
                ):
                    raise ValueError("Invalid source image path")
                if (
                    not db.query(SeriesImage.id)
                    .filter_by(
                        subject_id=sid,
                        source="tmdb",
                        source_id=image_path,
                        image_type=image_type,
                    )
                    .first()
                ):
                    db.add(
                        SeriesImage(
                            subject_id=sid,
                            source="tmdb",
                            source_id=image_path,
                            image_type=image_type,
                            original_url="https://image.tmdb.org/t/p/original"
                            + image_path,
                            retrieved_at=now,
                            rights_reference=bundle["rights_reference"],
                        )
                    )
                    db.flush()
        for kind in ("cast", "crew"):
            entries = obj.get("credits", {}).get(kind)
            if entries is None:
                entries = obj.get("guest_stars" if kind == "cast" else "crew", [])
            for entry in entries[:50]:
                if type(entry.get("id")) is not int or not entry.get("name"):
                    continue
                person = db.query(Person).filter_by(tmdb_id=entry["id"]).one_or_none()
                if person is None:
                    person = Person(tmdb_id=entry["id"], name=entry["name"])
                    db.add(person)
                    db.flush()
                credit_id = (
                    entry.get("credit_id")
                    or hashlib.sha256(
                        json.dumps(
                            [
                                kind,
                                entry["id"],
                                entry.get("character"),
                                entry.get("job"),
                            ]
                        ).encode()
                    ).hexdigest()
                )
                if (
                    not db.query(SeriesCredit.id)
                    .filter_by(
                        subject_id=sid, source="tmdb", source_credit_id=credit_id
                    )
                    .first()
                ):
                    db.add(
                        SeriesCredit(
                            subject_id=sid,
                            person_id=person.id,
                            source="tmdb",
                            source_credit_id=credit_id,
                            credit_type=kind,
                            character=entry.get("character"),
                            job=entry.get("job"),
                            department=entry.get("department"),
                            ordering=entry.get("order"),
                        )
                    )
        return assertion

    sid = subject(db, tv_show_id=show.id).id
    url = f"https://www.themoviedb.org/tv/{show.tmdb_id}"
    assertion = record(data, sid, "tmdb_tv", url, "SERIES_PREMIERE")
    editable = policy is None or policy.visibility == "DRAFT"
    enrich_scope(
        db, show, data, assertion, bundle["rights_reference"], new_show, editable
    )
    enrich_taxonomy(db, show, data, assertion, editable)
    titles = [
        {"title": data.get("name")},
        {"title": data.get("original_name")},
    ] + data.get("alternative_titles", {}).get("results", [])[:100]
    for alias in titles:
        title = alias.get("title")
        if (
            title
            and not db.query(SeriesAlias.id)
            .filter_by(subject_id=sid, locale="und", normalized_title=fold(title))
            .first()
        ):
            db.add(
                SeriesAlias(
                    subject_id=sid,
                    locale="und",
                    title=title,
                    normalized_title=fold(title),
                    country=alias.get("iso_3166_1"),
                    source_assertion_id=assertion.id,
                )
            )
            db.flush()
    for item in seasons:
        number = item.get("season_number")
        if type(number) is not int or number < 0:
            raise ValueError("Invalid season number")
        season = (
            db.query(SeriesSeason)
            .filter_by(tv_show_id=show.id, season_number=number)
            .one_or_none()
        )
        new_season = season is None
        if new_season:
            season = SeriesSeason(
                tv_show_id=show.id,
                season_number=number,
                name=item.get("name") or f"Season {number}",
                overview=item.get("overview"),
                air_date=valid_date(item.get("air_date")),
                episode_count=len(item.get("episodes", [])),
            )
            db.add(season)
            db.flush()
        ssid = subject(db, season_id=season.id).id
        season_assertion = record(
            item, ssid, "tmdb_season", url + f"/season/{number}", "SEASON_PREMIERE"
        )
        enrich_scope(
            db,
            season,
            {**item, "episode_count": len(item.get("episodes", []))},
            season_assertion,
            bundle["rights_reference"],
            new_season,
            editable and season.visibility == "DRAFT",
        )
        for ep in item.get("episodes", []):
            ep_number = ep.get("episode_number")
            if type(ep_number) is not int or ep_number < 0:
                raise ValueError("Invalid episode number")
            episode = (
                db.query(SeriesEpisode)
                .filter_by(season_id=season.id, episode_number=ep_number)
                .one_or_none()
            )
            new_episode = episode is None
            if new_episode:
                episode = SeriesEpisode(
                    season_id=season.id,
                    episode_number=ep_number,
                    name=ep.get("name") or f"Episode {ep_number}",
                    overview=ep.get("overview"),
                    air_date=valid_date(ep.get("air_date")),
                    runtime_minutes=(
                        None if ep.get("runtime") == 0 else ep.get("runtime")
                    ),
                )
                db.add(episode)
                db.flush()
            esid = subject(db, episode_id=episode.id).id
            episode_assertion = record(
                ep,
                esid,
                "tmdb_episode",
                url + f"/season/{number}/episode/{ep_number}",
                "EPISODE_AIR",
            )
            enrich_scope(
                db,
                episode,
                ep,
                episode_assertion,
                bundle["rights_reference"],
                new_episode,
                editable and episode.visibility == "DRAFT",
            )
    ingest_providers(db, show, bundle, run, now)
    run.status = "COMPLETE"
    run.counters = {"series_id": show.id, "seasons": len(seasons)}
    db.flush()
    return run
