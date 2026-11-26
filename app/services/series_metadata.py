"""Series-only projections. Source evidence is not a publication/review decision.

Only importer-owned DRAFT scalar values matching their last selected value may
refresh. Existing/manual/published values are staged for review. No deletions.
"""

import hashlib
import json
import re
from urllib.parse import parse_qs, urlsplit
from datetime import date, datetime, timezone

from app.config.settings import settings
from app.models.language import Language
from app.models.movie_metadata import ProductionCountry
from app.models.tv_show import TVShow
from app.models.series import (
    SeriesAuditEvent,
    SeriesClassification,
    SeriesEpisode,
    SeriesExternalId,
    SeriesGenreSourceMap,
    SeriesImage,
    SeriesOffer,
    SeriesProductionCountry,
    SeriesProviderSourceMap,
    SeriesReleaseEvent,
    SeriesSeason,
    SeriesSourceAssertion,
    SeriesSubject,
)
from app.models.genre import Genre
from app.services.series_availability import observe


def encoded(value):
    return value.isoformat() if isinstance(value, (date, datetime)) else value


def reviewed(db, subject_id):
    return (
        db.query(SeriesSourceAssertion.id)
        .filter(
            SeriesSourceAssertion.subject_id == subject_id,
            (SeriesSourceAssertion.confidence > 0)
            | SeriesSourceAssertion.verification_state.in_(["VERIFIED", "CONFIRMED"]),
        )
        .first()
        is not None
    )


def enrich_scope(db, row, obj, evidence, rights, is_new, editable):
    fields = (
        {
            "name": "name",
            "original_name": "original_name",
            "overview": "overview",
            "first_air_date": "first_air_date",
            "last_air_date": "last_air_date",
            "status": "status",
            "number_of_seasons": "number_of_seasons",
            "number_of_episodes": "number_of_episodes",
            "original_language": "original_language",
            "poster_path": "poster_path",
            "backdrop_path": "backdrop_path",
            "adult": "adult",
        }
        if isinstance(row, TVShow)
        else {
            "name": "name",
            "overview": "overview",
            "air_date": "air_date",
            **(
                {"poster_path": "poster_path", "episode_count": "episode_count"}
                if isinstance(row, SeriesSeason)
                else {"runtime_minutes": "runtime"}
            ),
        }
    )
    prior = (
        db.query(SeriesSourceAssertion)
        .filter_by(
            subject_id=evidence.subject_id,
            source="tmdb_tv",
            field_name="ingest_projection",
        )
        .order_by(SeriesSourceAssertion.id.desc())
        .first()
    )
    owned = (
        {attr: encoded(getattr(row, attr)) for attr in fields}
        if is_new
        else dict(prior.value) if prior else {}
    )
    if reviewed(db, evidence.subject_id):
        editable = False
    if prior:
        previous_time = (
            prior.observed_at.replace(tzinfo=timezone.utc)
            if prior.observed_at.tzinfo is None
            else prior.observed_at
        )
        if evidence.observed_at <= previous_time:
            editable = False
    before, after = {}, {}
    for attr, source in fields.items():
        if source not in obj:
            continue
        incoming = obj[source]
        # Missing upstream values never erase a selected value.
        if incoming is None or incoming == "":
            continue
        if attr == "runtime_minutes" and incoming == 0:
            continue  # Zero denotes an unknown source runtime, never a real length.
        if attr.endswith("date"):
            incoming = date.fromisoformat(incoming)
        if attr in {
            "runtime_minutes",
            "number_of_seasons",
            "number_of_episodes",
            "episode_count",
        }:
            if type(incoming) is not int or incoming < (
                1 if attr == "runtime_minutes" else 0
            ):
                raise ValueError("Invalid metadata count/runtime")
        current = getattr(row, attr)
        if attr == "adult" and type(incoming) is not bool:
            raise ValueError("Invalid source safety flag")
        if (
            attr in {"air_date", "first_air_date"}
            and db.query(SeriesReleaseEvent.id)
            .filter(
                SeriesReleaseEvent.subject_id == evidence.subject_id,
                SeriesReleaseEvent.is_current.is_(True),
                SeriesReleaseEvent.state != "ANNOUNCED",
            )
            .first()
        ):
            continue  # An accepted/cancelled/postponed date requires review.
        if attr == "adult" and current is True and incoming is not True:
            continue  # Source refresh cannot clear an existing safety restriction.
        if is_new:
            # Initial writes by apply_bundle are now tracked explicitly.
            setattr(row, attr, incoming)
            owned[attr] = encoded(incoming)
        elif editable and attr in owned and encoded(current) == owned[attr]:
            if incoming != current:
                before[attr], after[attr] = encoded(current), encoded(incoming)
                setattr(row, attr, incoming)
            owned[attr] = encoded(incoming)
    if owned:
        db.add(
            SeriesSourceAssertion(
                subject_id=evidence.subject_id,
                source="tmdb_tv",
                source_url=evidence.source_url,
                external_key=evidence.external_key,
                field_name="ingest_projection",
                value=owned,
                observed_at=evidence.observed_at,
                confidence=0,
                verification_state="SOURCE_REPORTED",
                ingest_run_id=evidence.ingest_run_id,
                payload_digest=evidence.payload_digest,
            )
        )
    if before or is_new:
        db.add(
            SeriesAuditEvent(
                actor_kind="system",
                entity=f"series_subject:{evidence.subject_id}",
                operation="IMPORT" if is_new else "REFRESH",
                before=before,
                after=after,
                reason="Importer-owned draft values only; source reported, not independently verified",
            )
        )
    # External namespaces are scoped to avoid TV/movie/season collisions.
    from app.services.series_ingestion import external_id

    scope = (
        "tv"
        if isinstance(row, TVShow)
        else "season" if isinstance(row, SeriesSeason) else "episode"
    )
    for key in ("imdb_id", "tvdb_id", "wikidata_id"):
        value = obj.get("external_ids", {}).get(key)
        if value is not None:
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", str(value)):
                raise ValueError("Invalid external identity")
            external_id(
                db, evidence.subject_id, f"{key}:{scope}", value, evidence.source_url
            )
    # Retain bounded original artwork references, never download media.
    for group, kind in (
        ("posters", "poster"),
        ("backdrops", "backdrop"),
        ("stills", "still"),
    ):
        seen_paths = set()
        for image in obj.get("images", {}).get(group, [])[:10]:
            path = image.get("file_path")
            if (
                not isinstance(path, str)
                or not re.fullmatch(r"/[A-Za-z0-9_.-]+", path)
                or ".." in path
            ):
                raise ValueError("Invalid source image path")
            if path in seen_paths:
                continue
            seen_paths.add(path)
            pending = any(
                isinstance(pending_obj, SeriesImage)
                and pending_obj.subject_id == evidence.subject_id
                and pending_obj.source == "tmdb"
                and pending_obj.source_id == path
                and pending_obj.image_type == kind
                for pending_obj in db.new
            )
            present = (
                db.query(SeriesImage)
                .filter_by(
                    subject_id=evidence.subject_id,
                    source="tmdb",
                    source_id=path,
                    image_type=kind,
                )
                .first()
            )
            if not present and not pending:
                db.add(
                    SeriesImage(
                        subject_id=evidence.subject_id,
                        source="tmdb",
                        source_id=path,
                        image_type=kind,
                        original_url="https://image.tmdb.org/t/p/original" + path,
                        width=image.get("width"),
                        height=image.get("height"),
                        locale=image.get("iso_639_1"),
                        retrieved_at=evidence.observed_at,
                        rights_reference=rights,
                    )
                )
                db.flush()
    # Refresh only importer ANNOUNCED dates. Reviewed event decisions stay locked.
    key = "first_air_date" if isinstance(row, TVShow) else "air_date"
    if editable and obj.get(key) and encoded(getattr(row, key)) == obj[key]:
        when = date.fromisoformat(obj[key])
        event = (
            db.query(SeriesReleaseEvent)
            .filter_by(subject_id=evidence.subject_id, is_current=True)
            .filter(SeriesReleaseEvent.event_key.like("tmdb:%"))
            .first()
        )
        if (
            event
            and event.state == "ANNOUNCED"
            and (event.year, event.month, event.day)
            != (when.year, when.month, when.day)
        ):
            event.is_current = False
            db.flush()
            db.add(
                SeriesReleaseEvent(
                    subject_id=event.subject_id,
                    event_key=event.event_key,
                    kind=event.kind,
                    country="ZZ",
                    year=when.year,
                    month=when.month,
                    day=when.day,
                    precision="DAY",
                    state="ANNOUNCED",
                    accepted_assertion_id=evidence.id,
                    supersedes_event_id=event.id,
                )
            )


def enrich_taxonomy(db, show, obj, evidence, editable):
    if not editable or reviewed(db, evidence.subject_id):
        return
    # Additive links to reviewed genre mappings; never match numeric movie IDs.
    for item in obj.get("genres", [])[:50]:
        mapping = (
            db.query(SeriesGenreSourceMap)
            .filter_by(source="tmdb_tv", source_genre_id=str(item["id"]))
            .first()
        )
        if mapping:
            genre = db.get(Genre, mapping.genre_id)
            if genre not in show.genres:
                show.genres.append(genre)
    languages = {
        x.get("iso_639_1"): x.get("english_name")
        for x in obj.get("spoken_languages", [])
    }
    for code in obj.get("languages", [])[:100]:
        # Shared registry supports ISO 639-1 only; retain other codes in assertions.
        if not isinstance(code, str) or not re.fullmatch("[a-z]{2}", code):
            continue
        language = db.query(Language).filter_by(iso_639_1=code).first()
        if language is None and languages.get(code):
            language = Language(iso_639_1=code, english_name=languages[code])
            db.add(language)
            db.flush()
        if language is not None and language not in show.languages:
            show.languages.append(language)
    # Origin countries are retained verbatim in assertions, never relabelled as
    # production countries. Production-country links require explicit source rows.
    for item in obj.get("production_countries", [])[:100]:
        code = item.get("iso_3166_1")
        if (
            not isinstance(code, str)
            or not re.fullmatch("[A-Z]{2}", code)
            or not item.get("name")
        ):
            continue
        country = db.query(ProductionCountry).filter_by(iso_3166_1=code).first()
        if country is None:
            country = ProductionCountry(iso_3166_1=code, name=item["name"])
            db.add(country)
            db.flush()
        if not db.get(SeriesProductionCountry, (show.id, country.id)):
            db.add(
                SeriesProductionCountry(
                    tv_show_id=show.id, production_country_id=country.id
                )
            )
            db.flush()
    if any(g.get("id") == 16 for g in obj.get("genres", [])):
        for scheme in (
            ["animation", "anime"]
            if "JP" in obj.get("origin_country", [])
            else ["animation"]
        ):
            if (
                not db.query(SeriesClassification.id)
                .filter_by(tv_show_id=show.id, scheme=scheme)
                .first()
            ):
                db.add(
                    SeriesClassification(
                        tv_show_id=show.id,
                        scheme=scheme,
                        value=scheme,
                        review_state="CANDIDATE",
                        source_assertion_id=evidence.id,
                    )
                )


def ingest_providers(db, show, bundle, run, now):
    payloads = bundle.get("providers", [])
    if not payloads:
        return
    if (
        not settings.SERIES_AVAILABILITY_ENABLED
        or not settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
    ):
        raise ValueError("Availability sourcing is not approved")
    if len(payloads) > 20:
        raise ValueError("Too many provider scopes")
    timestamp = datetime.fromisoformat(bundle["observed_at"])
    if timestamp.tzinfo is None or timestamp > now:
        raise ValueError("Invalid source observation time")
    kinds = {
        "flatrate": "SUBSCRIPTION",
        "free": "FREE",
        "ads": "ADS",
        "rent": "RENT",
        "buy": "BUY",
    }
    for entry in payloads:
        number = entry["season_number"]
        if number is None:
            scope = db.query(SeriesSubject).filter_by(tv_show_id=show.id).one()
        else:
            season = (
                db.query(SeriesSeason)
                .filter_by(tv_show_id=show.id, season_number=number)
                .one()
            )
            scope = db.query(SeriesSubject).filter_by(season_id=season.id).one()
        payload = entry["payload"]
        if not isinstance(payload.get("results"), dict):
            raise ValueError("Incomplete provider response")
        for country, offers in payload["results"].items():
            if not re.fullmatch("[A-Z]{2}", country) or not isinstance(offers, dict):
                raise ValueError("Invalid provider territory")
            link = offers.get("link")
            if link:
                url = urlsplit(link)
                if (
                    url.scheme != "https"
                    or url.hostname != "www.themoviedb.org"
                    or url.username
                    or url.password
                    or url.port not in (None, 443)
                    or url.fragment
                    or not re.fullmatch(
                        r"/tv/" + str(show.tmdb_id) + r"(?:-[A-Za-z0-9-]+)?/watch",
                        url.path,
                    )
                ):
                    raise ValueError("Invalid scoped provider link")
                if url.query:
                    # Preserve the exact supplied URL in evidence. Existing Phase 3
                    # link policy does not support query URLs: omit the actionable
                    # link rather than remove territory context or weaken it.
                    if parse_qs(url.query, strict_parsing=True) != {
                        "locale": [country]
                    }:
                        raise ValueError("Unsupported provider link query")
                    link = None
            # Empty/missing territory is UNKNOWN, never an inferred absence.
            evidence = SeriesSourceAssertion(
                subject_id=scope.id,
                source="tmdb_justwatch",
                source_url=f"https://www.themoviedb.org/tv/{show.tmdb_id}/watch",
                external_key=f"tv:{show.tmdb_id}:{number}:{country}",
                field_name="availability",
                value=offers,
                observed_at=timestamp,
                confidence=0,
                verification_state="SOURCE_REPORTED",
                ingest_run_id=run.id,
                payload_digest=hashlib.sha256(
                    json.dumps(offers, sort_keys=True).encode()
                ).hexdigest(),
            )
            db.add(evidence)
            db.flush()
            seen = set()
            for key, kind in kinds.items():
                for provider in offers.get(key, []):
                    mapping = (
                        db.query(SeriesProviderSourceMap)
                        .filter_by(
                            source="tmdb_watch",
                            external_provider_id=str(provider["provider_id"]),
                        )
                        .first()
                    )
                    if not mapping:
                        continue  # Unmapped brands stay evidence; never fuzzy merge.
                    identity = (mapping.platform_id, kind)
                    if identity in seen:
                        continue
                    seen.add(identity)
                    # Single source remains unverified. Review explicitly accepts
                    # the projection; this adapter never overrides confirmed data.
                    observe(
                        db,
                        subject_id=scope.id,
                        provider_id=mapping.platform_id,
                        country=country,
                        offer_type=kind,
                        state="PRESENT",
                        observed_at=timestamp,
                        assertion_id=evidence.id,
                        complete=True,
                        idempotency_key=hashlib.sha256(
                            f"{run.id}:{scope.id}:{country}:{identity}".encode()
                        ).hexdigest(),
                        accept=False,
                        watch_url=link,
                    )
