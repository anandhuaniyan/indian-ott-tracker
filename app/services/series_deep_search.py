"""Live, read-only TMDB TV Series Deep Search service (isolated from Movie Deep Search)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from typing import Any

import redis
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.tv_show import TVShow
from app.repositories import series_repository as repo
from app.services.languages import language_filter_codes, language_name, normalize_language_code
from app.services.series_requests import SERIES_PLATFORM_OPTIONS
from app.services.tmdb.client import TMDbClient

_PROVIDER_ALIAS_MAP: dict[str, str] = {
    "netflix": "Netflix",
    "netflix basic with ads": "Netflix",
    "amazon prime video": "Prime Video",
    "prime video": "Prime Video",
    "amazon video": "Prime Video",
    "amazon prime": "Prime Video",
    "jiohotstar": "JioHotstar",
    "disney+ hotstar": "JioHotstar",
    "disney plus hotstar": "JioHotstar",
    "hotstar": "JioHotstar",
    "jiocinema": "JioHotstar",
    "sony liv": "SonyLIV",
    "sonyliv": "SonyLIV",
    "zee5": "ZEE5",
    "sun nxt": "Sun NXT",
    "manorama max": "ManoramaMAX",
    "manoramamax": "ManoramaMAX",
    "aha": "Aha",
    "hoichoi": "Hoichoi",
    "apple tv": "Apple TV+",
    "apple tv+": "Apple TV+",
    "apple tv plus": "Apple TV+",
}

_CANONICAL_PLATFORM_SET = {p for p in SERIES_PLATFORM_OPTIONS if p != "Other"}


def normalize_series_provider_name(name: str | None) -> str:
    raw = str(name or "").strip()
    if not raw:
        return ""
    return _PROVIDER_ALIAS_MAP.get(raw.lower(), raw)


def normalize_series_in_providers(providers_payload: dict | None) -> list[dict[str, Any]]:
    """Extract and normalize Indian (IN) TV watch providers from TMDB payload."""
    india = ((providers_payload or {}).get("results") or {}).get("IN") or {}
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for offer_type in ("flatrate", "free", "ads", "rent", "buy"):
        for raw_item in india.get(offer_type) or []:
            canonical = normalize_series_provider_name(raw_item.get("provider_name"))
            if not canonical:
                continue
            dedupe_key = canonical.casefold()
            if dedupe_key in seen:
                continue
            seen.add(dedupe_key)
            items.append(
                {
                    "id": raw_item.get("provider_id"),
                    "name": canonical,
                    "logo_path": raw_item.get("logo_path") or None,
                    "type": offer_type,
                }
            )
    return items


class SeriesDeepSearchService:
    """Fetch live TMDB TV records + Indian OTT availability and annotate local TVShow matches."""

    SEARCH_TTL = 600
    DETAIL_TTL = 2700
    MAX_LANGUAGE_SCAN_PAGES = 4
    MAX_ENRICHED_RESULTS = 8

    def __init__(
        self,
        db: Session,
        *,
        client: TMDbClient | None = None,
        cache: Any | None = None,
    ):
        self.db = db
        self.client = client or TMDbClient(request_delay=0.05, max_retries=2, timeout=10.0)
        self.cache = cache
        if cache is None:
            try:
                self.cache = redis.from_url(
                    settings.REDIS_URL,
                    socket_connect_timeout=0.2,
                    socket_timeout=0.2,
                )
            except Exception:
                self.cache = None

    @staticmethod
    def configured() -> bool:
        return bool(settings.TMDB_API_KEY or settings.TMDB_ACCESS_TOKEN)

    @staticmethod
    def _cache_key(endpoint: str, params: dict[str, Any]) -> str:
        signature = json.dumps(
            [endpoint, sorted(params.items())],
            separators=(",", ":"),
            default=str,
        )
        return "series-deep-search:v1:" + hashlib.sha256(signature.encode()).hexdigest()

    def _cached(
        self,
        endpoint: str,
        params: dict[str, Any],
        ttl: int,
        loader: Callable[[], dict],
    ) -> dict:
        key = self._cache_key(endpoint, params)
        if self.cache is not None:
            try:
                cached = self.cache.get(key)
                if cached:
                    if isinstance(cached, bytes):
                        cached = cached.decode("utf-8")
                    return json.loads(cached)
            except Exception:
                pass
        payload = loader()
        if self.cache is not None:
            try:
                self.cache.setex(key, ttl, json.dumps(payload, separators=(",", ":")))
            except Exception:
                pass
        return payload

    def _get(self, endpoint: str, *, ttl: int, **params: Any) -> dict:
        if not self.configured():
            raise RuntimeError("TMDB access is not configured")
        cleaned = {key: value for key, value in params.items() if value not in (None, "")}
        return self._cached(
            endpoint,
            cleaned,
            ttl,
            lambda: self.client.get(endpoint, **cleaned),
        )

    def _local_series_matches(self, items: list[dict]) -> dict[int, int]:
        tmdb_ids = {item.get("id") for item in items if item.get("id")}
        if not tmdb_ids:
            return {}
        return {
            tmdb_id: local_id
            for tmdb_id, local_id in (
                repo.public_query(self.db)
                .with_entities(TVShow.tmdb_id, TVShow.id)
                .filter(TVShow.tmdb_id.in_(tmdb_ids))
                .all()
            )
        }

    def _enrich_tv_record(self, tmdb_id: int) -> dict | None:
        try:
            return self._get(
                f"/tv/{tmdb_id}",
                ttl=self.DETAIL_TTL,
                append_to_response="watch/providers",
            )
        except Exception:
            return None

    @staticmethod
    def _rank_tv_results(query: str, items: list[dict]) -> list[dict]:
        folded = " ".join(query.casefold().split())

        def score(item: dict) -> tuple[int, int, float]:
            name = " ".join((item.get("name") or "").casefold().split())
            orig = " ".join((item.get("original_name") or "").casefold().split())
            exact = 2 if (name == folded or orig == folded) else (1 if folded in name or folded in orig else 0)
            has_poster = 1 if item.get("poster_path") else 0
            pop = float(item.get("popularity") or 0.0)
            return (-exact, -has_poster, -pop)

        return sorted(items, key=score)

    @staticmethod
    def _serialize_series_item(
        summary: dict,
        detail: dict | None,
        local_id: int | None,
    ) -> dict[str, Any]:
        merged = detail or summary
        tmdb_id = merged.get("id") or summary.get("id")
        title = merged.get("name") or summary.get("name") or merged.get("original_name") or "Untitled Series"
        original_name = merged.get("original_name") or summary.get("original_name")
        first_air_date = (merged.get("first_air_date") or summary.get("first_air_date") or "")[:10] or None
        first_air_year = int(first_air_date[:4]) if first_air_date and first_air_date[:4].isdigit() else None
        raw_lang = merged.get("original_language") or summary.get("original_language")
        lang_code = normalize_language_code(raw_lang)
        lang_display = language_name(lang_code)

        genre_ids = set(summary.get("genre_ids") or []) | {
            g.get("id") for g in (merged.get("genres") or []) if g.get("id") is not None
        }
        is_anime = bool(lang_code == "ja" and 16 in genre_ids)

        providers_in = normalize_series_in_providers((detail or {}).get("watch/providers"))
        suggested_platform = next(
            (p["name"] for p in providers_in if p["name"] in _CANONICAL_PLATFORM_SET),
            providers_in[0]["name"] if providers_in else None,
        )

        num_seasons = (detail or {}).get("number_of_seasons")
        if num_seasons is None and (detail or {}).get("seasons"):
            num_seasons = len([s for s in detail["seasons"] if (s.get("season_number") or 0) > 0])

        return {
            "id": tmdb_id,
            "tmdb_id": tmdb_id,
            "name": title,
            "title": title,
            "original_name": original_name,
            "first_air_date": first_air_date,
            "first_air_year": first_air_year,
            "original_language": lang_code,
            "original_language_name": lang_display,
            "overview": merged.get("overview") or summary.get("overview") or None,
            "poster_path": merged.get("poster_path") or summary.get("poster_path") or None,
            "backdrop_path": merged.get("backdrop_path") or summary.get("backdrop_path") or None,
            "popularity": merged.get("popularity") if merged.get("popularity") is not None else summary.get("popularity"),
            "vote_average": merged.get("vote_average") if merged.get("vote_average") is not None else summary.get("vote_average"),
            "vote_count": merged.get("vote_count") if merged.get("vote_count") is not None else summary.get("vote_count"),
            "number_of_seasons": num_seasons,
            "status": (detail or {}).get("status") or None,
            "is_anime": is_anime,
            "watch_providers_in": providers_in,
            "suggested_platform": suggested_platform,
            "local_series_id": local_id,
            "in_library": local_id is not None,
            "url": f"/series/{local_id}" if local_id is not None else None,
        }

    def search_series(
        self,
        query: str,
        *,
        language: str | None = None,
        year: int | None = None,
        page: int = 1,
    ) -> dict[str, Any]:
        clean_lang = (language or "").strip().lower()
        effective_lang = "ja" if clean_lang == "anime" else (None if clean_lang in ("", "all", "other") else clean_lang)
        language_codes = language_filter_codes(effective_lang) if effective_lang else None

        params: dict[str, Any] = {
            "query": query,
            "page": page,
            "include_adult": False,
            "first_air_date_year": year,
        }
        payload = self._get("/search/tv", ttl=self.SEARCH_TTL, **params)
        total_tmdb_pages = min(payload.get("total_pages") or 0, 50)

        if not language_codes:
            raw = self._rank_tv_results(query, payload.get("results") or [])
            total_results = payload.get("total_results") or len(raw)
            total_pages = total_tmdb_pages or (1 if raw else 0)
            result_page = payload.get("page", page)
        elif total_tmdb_pages > 1 and page <= self.MAX_LANGUAGE_SCAN_PAGES:
            scan_limit = min(total_tmdb_pages, self.MAX_LANGUAGE_SCAN_PAGES)
            collected: list[dict] = []
            seen_ids: set[int] = set()
            for scan_page in range(1, scan_limit + 1):
                page_payload = (
                    payload
                    if scan_page == page
                    else self._get("/search/tv", ttl=self.SEARCH_TTL, **(params | {"page": scan_page}))
                )
                for item in page_payload.get("results") or []:
                    if normalize_language_code(item.get("original_language")) not in language_codes:
                        continue
                    item_id = item.get("id")
                    if item_id is not None:
                        if item_id in seen_ids:
                            continue
                        seen_ids.add(item_id)
                    collected.append(item)
            ranked = self._rank_tv_results(query, collected)
            page_size = 20
            start = (page - 1) * page_size
            raw = ranked[start : start + page_size]
            total_results = len(ranked)
            total_pages = (total_results + page_size - 1) // page_size if total_results else 0
            result_page = page
        else:
            raw = [
                item
                for item in (payload.get("results") or [])
                if normalize_language_code(item.get("original_language")) in language_codes
            ]
            raw = self._rank_tv_results(query, raw)
            total_results = len(raw)
            total_pages = (1 if raw else 0) if total_tmdb_pages <= 1 else total_tmdb_pages
            result_page = payload.get("page", page)

        matches = self._local_series_matches(raw)
        results: list[dict[str, Any]] = []
        for idx, item in enumerate(raw):
            tmdb_id = item.get("id")
            detail = (
                self._enrich_tv_record(int(tmdb_id))
                if tmdb_id and idx < self.MAX_ENRICHED_RESULTS
                else None
            )
            results.append(self._serialize_series_item(item, detail, matches.get(tmdb_id)))

        return {
            "source": "live",
            "page": result_page,
            "total_pages": total_pages,
            "total_results": total_results,
            "results": results,
        }

    def verify_series(self, tmdb_id: int) -> dict[str, Any]:
        """Return a small authoritative TMDB TV snapshot for SeriesRequest verification."""
        payload = self._get(
            f"/tv/{tmdb_id}",
            ttl=self.SEARCH_TTL,
            append_to_response="external_ids,watch/providers",
        )
        title = payload.get("name") or payload.get("original_name")
        if payload.get("id") != tmdb_id or not title:
            raise ValueError("Invalid live TV series record")

        raw_lang = payload.get("original_language")
        lang_code = normalize_language_code(raw_lang)
        providers_in = normalize_series_in_providers(payload.get("watch/providers"))
        suggested_platform = next(
            (p["name"] for p in providers_in if p["name"] in _CANONICAL_PLATFORM_SET),
            providers_in[0]["name"] if providers_in else None,
        )
        genre_ids = {g.get("id") for g in (payload.get("genres") or []) if g.get("id") is not None}
        return {
            "tmdb_id": tmdb_id,
            "verified_title": str(title).strip(),
            "original_title": payload.get("original_name") or None,
            "first_air_date": (payload.get("first_air_date") or "")[:10] or None,
            "original_language": lang_code,
            "language_name": language_name(lang_code),
            "poster_path": payload.get("poster_path") or None,
            "backdrop_path": payload.get("backdrop_path") or None,
            "overview": payload.get("overview") or None,
            "genres": [item.get("name") for item in (payload.get("genres") or []) if item.get("name")],
            "status": payload.get("status") or None,
            "number_of_seasons": payload.get("number_of_seasons"),
            "is_anime": bool(lang_code == "ja" and 16 in genre_ids),
            "imdb_id": ((payload.get("external_ids") or {}).get("imdb_id") or None),
            "suggested_platform": suggested_platform,
        }
