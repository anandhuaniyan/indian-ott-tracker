"""Programmatic Language x Platform SEO Hubs for Movies and TV Series.

Enforces strict Indian original language isolation (ml, ta, te, hi, kn, bn, mr, pa, gu, or, as)
with zero foreign dubs or non-Indian title leaks.
"""

from __future__ import annotations

from math import ceil
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.languages import INDIAN_ORIGINAL_LANGUAGE_CODES
from app.services.ott_providers import PUBLIC_OTT_STATES

# Clean slug to code & display name
INDIAN_LANGUAGE_SLUG_MAP: dict[str, tuple[str, str]] = {
    "malayalam": ("ml", "Malayalam"),
    "tamil": ("ta", "Tamil"),
    "telugu": ("te", "Telugu"),
    "hindi": ("hi", "Hindi"),
    "kannada": ("kn", "Kannada"),
    "bengali": ("bn", "Bengali"),
    "marathi": ("mr", "Marathi"),
    "punjabi": ("pa", "Punjabi"),
    "gujarati": ("gu", "Gujarati"),
    "odia": ("or", "Odia"),
    "assamese": ("as", "Assamese"),
}

# Reverse lookup: code -> (slug, display_name)
INDIAN_CODE_TO_SLUG_MAP: dict[str, tuple[str, str]] = {
    code: (slug, name) for slug, (code, name) in INDIAN_LANGUAGE_SLUG_MAP.items()
}

# Canonical platform slugs to display names and search aliases
PLATFORM_SLUG_MAP: dict[str, tuple[str, list[str]]] = {
    "netflix": ("Netflix", ["Netflix", "Netflix Kids"]),
    "prime-video": (
        "Prime Video",
        [
            "Prime Video",
            "Amazon Prime Video",
            "Amazon Prime Video with Ads",
            "Amazon Video",
        ],
    ),
    "jiohotstar": (
        "JioHotstar",
        ["JioHotstar", "Hotstar", "Disney+ Hotstar", "Disney Plus Hotstar"],
    ),
    "sonyliv": ("SonyLIV", ["SonyLIV", "Sony LIV", "Sony Liv"]),
    "sony-liv": ("SonyLIV", ["SonyLIV", "Sony LIV", "Sony Liv"]),
    "zee5": ("ZEE5", ["ZEE5", "Zee 5"]),
    "sun-nxt": ("Sun NXT", ["Sun NXT", "SunNXT"]),
    "manoramamax": (
        "ManoramaMAX",
        ["ManoramaMAX", "Manorama Max", "ManoramaMAX Amazon Channel"],
    ),
    "aha": ("aha", ["aha", "Aha"]),
    "hoichoi": ("Hoichoi", ["Hoichoi", "hoichoi"]),
    "mx-player": ("MX Player", ["MX Player", "Amazon MX Player", "mx player"]),
    "apple-tv-plus": (
        "Apple TV+",
        ["Apple TV", "Apple TV+", "Apple TV Store"],
    ),
    "apple-tv": ("Apple TV", ["Apple TV", "Apple TV+", "Apple TV Store"]),
    "simply-south": ("Simply South", ["Simply South", "simply-south"]),
    "etv-win": ("ETV Win", ["ETV Win", "etvwin"]),
    "lionsgate-play": ("Lionsgate Play", ["Lionsgate Play", "lionsgate play"]),
}


def parse_hub_slug(hub_slug: str) -> tuple[str, str, str, str, str] | None:
    """Parse {language}-on-{platform} slug.

    Returns: (lang_code, lang_slug, lang_name, platform_slug, platform_name) or None.
    """
    if not hub_slug or "-on-" not in hub_slug:
        return None

    parts = hub_slug.split("-on-", 1)
    if len(parts) != 2:
        return None

    lang_slug = parts[0].strip().lower()
    platform_slug = parts[1].strip().lower()

    if lang_slug not in INDIAN_LANGUAGE_SLUG_MAP:
        return None

    lang_code, lang_name = INDIAN_LANGUAGE_SLUG_MAP[lang_slug]
    if lang_code not in INDIAN_ORIGINAL_LANGUAGE_CODES:
        return None

    if platform_slug not in PLATFORM_SLUG_MAP:
        return None

    platform_name, _ = PLATFORM_SLUG_MAP[platform_slug]
    return lang_code, lang_slug, lang_name, platform_slug, platform_name


def get_movie_hub_query(
    db: Session,
    lang_code: str,
    platform_slug: str,
):
    """Return base SQLAlchemy query for movies matching Indian language & platform."""
    from app.api.v1.public import _movie_query, _provider_aliases

    # Get provider aliases
    _, aliases = _provider_aliases(db, platform_slug)
    if not aliases and platform_slug in PLATFORM_SLUG_MAP:
        aliases = PLATFORM_SLUG_MAP[platform_slug][1]

    return (
        _movie_query(db)
        .filter(
            Movie.original_language == lang_code,
            Movie.safety_public_visibility == "FULL",
            Movie.ott_availabilities.any(
                and_(
                    OttAvailability.provider.in_(aliases),
                    func.upper(OttAvailability.country) == "IN",
                    OttAvailability.status.in_(PUBLIC_OTT_STATES),
                )
            ),
        )
    )


def get_series_hub_query(
    db: Session,
    lang_code: str,
    platform_slug: str,
):
    """Return base query for TV series matching Indian language & platform."""
    from app.models.tv_show import TVShow
    from app.models.series import SeriesOffer, SeriesSubject
    from app.models.ott_platform import OttPlatform
    from app.repositories.series_repository import public_query as series_public_query

    # Resolve platform slugs/aliases
    platform_name, aliases = PLATFORM_SLUG_MAP.get(platform_slug, (platform_slug, [platform_slug]))
    platform_slugs_to_match = {platform_slug}
    if platform_slug == "sonyliv":
        platform_slugs_to_match.add("sony-liv")
    elif platform_slug == "sony-liv":
        platform_slugs_to_match.add("sonyliv")

    return (
        series_public_query(db)
        .join(SeriesSubject, SeriesSubject.tv_show_id == TVShow.id)
        .join(SeriesOffer, SeriesOffer.subject_id == SeriesSubject.id)
        .join(OttPlatform, OttPlatform.id == SeriesOffer.provider_id)
        .filter(
            TVShow.original_language == lang_code,
            SeriesOffer.country == "IN",
            or_(
                OttPlatform.slug.in_(platform_slugs_to_match),
                OttPlatform.name.in_(aliases),
            ),
        )
        .distinct()
    )


def get_hub_data(
    db: Session,
    media_type: str,
    hub_slug: str,
    page: int = 1,
    page_size: int = 24,
    sort: str = "popularity",
) -> dict[str, Any] | None:
    """Fetch programmatic hub data with strict Indian language isolation.

    Returns None if the slug is invalid or contains < 3 titles.
    """
    media_type = media_type.lower()
    if media_type not in ("movies", "series"):
        return None

    parsed = parse_hub_slug(hub_slug)
    if not parsed:
        return None

    lang_code, lang_slug, lang_name, platform_slug, platform_name = parsed

    if media_type == "movies":
        query = get_movie_hub_query(db, lang_code, platform_slug)
        total_count = query.count()
        if total_count < 3:
            return None

        # Sorting
        if sort == "latest":
            query = query.order_by(Movie.release_date.desc().nullslast(), Movie.id.desc())
        elif sort == "highest-rated":
            query = query.order_by(Movie.rating.desc().nullslast(), Movie.vote_count.desc().nullslast(), Movie.id.desc())
        elif sort == "name":
            query = query.order_by(Movie.title.asc(), Movie.id.desc())
        else:  # popularity default
            query = query.order_by(Movie.popularity.desc().nullslast(), Movie.release_date.desc().nullslast(), Movie.id.desc())

        from app.api.v1.public import cards
        rows = query.offset((page - 1) * page_size).limit(page_size).all()
        items = cards(rows)

        # Extract top-rated titles for FAQ
        top_titles_sample = [item.get("title") for item in items[:3] if item.get("title")]
    else:
        query = get_series_hub_query(db, lang_code, platform_slug)
        total_count = query.count()
        if total_count < 3:
            return None

        from app.models.tv_show import TVShow
        if sort == "latest":
            query = query.order_by(TVShow.first_air_date.desc().nullslast(), TVShow.id.desc())
        elif sort == "highest-rated":
            query = query.order_by(TVShow.vote_average.desc().nullslast(), TVShow.vote_count.desc().nullslast(), TVShow.id.desc())
        elif sort == "name":
            query = query.order_by(TVShow.name.asc(), TVShow.id.desc())
        else:  # popularity
            query = query.order_by(TVShow.popularity.desc().nullslast(), TVShow.first_air_date.desc().nullslast(), TVShow.id.desc())

        rows = query.offset((page - 1) * page_size).limit(page_size).all()
        from app.repositories.series_repository import summary
        items = [summary(show) for show in rows]

        top_titles_sample = [item.get("name") for item in items[:3] if item.get("name")]

    media_label = "Movies" if media_type == "movies" else "TV Series"
    media_lower = "movies" if media_type == "movies" else "TV series"

    top_picks_str = (
        f'including "{", ".join(top_titles_sample)}"'
        if top_titles_sample
        else "featuring acclaimed popular titles"
    )

    faqs = [
        {
            "question": f"How many {lang_name} {media_lower} are available on {platform_name} in India?",
            "answer": (
                f"Currently, there are {total_count} verified {lang_name} {media_lower} streaming on "
                f"{platform_name} in India, catalogued and checked by OTT Tracker."
            ),
        },
        {
            "question": f"What are the top-rated {lang_name} {media_lower} to watch on {platform_name}?",
            "answer": (
                f"Top picks streaming on {platform_name} {top_picks_str} with verified availability. "
                f"You can sort this hub by IMDb rating or release date to find what to watch next."
            ),
        },
        {
            "question": f"How often is the {lang_name} {platform_name} catalog updated?",
            "answer": (
                f"OTT Tracker monitors streaming availability daily across all verified Indian digital release "
                f"providers including {platform_name}."
            ),
        },
    ]

    seo_title = f"{lang_name} {media_label} on {platform_name} | OTT Releases & Watch Online"
    seo_description = (
        f"Discover {total_count}+ verified {lang_name} {media_lower} streaming on {platform_name} in India. "
        f"Browse latest releases, ratings, and streaming information on OTT Tracker."
    )
    canonical_path = f"/{media_type}/{hub_slug}"

    total_pages = ceil(total_count / page_size) if total_count > 0 else 1

    return {
        "media_type": media_type,
        "hub_slug": hub_slug,
        "language": {
            "code": lang_code,
            "slug": lang_slug,
            "name": lang_name,
        },
        "platform": {
            "slug": platform_slug,
            "name": platform_name,
        },
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": items,
        "seo": {
            "title": seo_title,
            "description": seo_description,
            "canonical_path": canonical_path,
        },
        "faq": faqs,
    }


def get_active_hubs(db: Session, min_count: int = 3) -> dict[str, list[dict[str, Any]]]:
    """Return all valid Language x Platform combinations with >= min_count titles."""
    active_movies: list[dict[str, Any]] = []
    active_series: list[dict[str, Any]] = []

    # Movies
    for lang_slug, (lang_code, lang_name) in INDIAN_LANGUAGE_SLUG_MAP.items():
        for plat_slug, (plat_name, _) in PLATFORM_SLUG_MAP.items():
            if plat_slug in ("apple-tv-plus", "sony-liv"):
                continue  # Skip redundant alias keys in index
            cnt = get_movie_hub_query(db, lang_code, plat_slug).count()
            if cnt >= min_count:
                active_movies.append({
                    "media_type": "movies",
                    "hub_slug": f"{lang_slug}-on-{plat_slug}",
                    "path": f"/movies/{lang_slug}-on-{plat_slug}",
                    "language_code": lang_code,
                    "language_slug": lang_slug,
                    "language_name": lang_name,
                    "platform_slug": plat_slug,
                    "platform_name": plat_name,
                    "count": cnt,
                })

    # Series
    for lang_slug, (lang_code, lang_name) in INDIAN_LANGUAGE_SLUG_MAP.items():
        for plat_slug, (plat_name, _) in PLATFORM_SLUG_MAP.items():
            if plat_slug in ("apple-tv-plus", "sony-liv"):
                continue
            cnt = get_series_hub_query(db, lang_code, plat_slug).count()
            if cnt >= min_count:
                active_series.append({
                    "media_type": "series",
                    "hub_slug": f"{lang_slug}-on-{plat_slug}",
                    "path": f"/series/{lang_slug}-on-{plat_slug}",
                    "language_code": lang_code,
                    "language_slug": lang_slug,
                    "language_name": lang_name,
                    "platform_slug": plat_slug,
                    "platform_name": plat_name,
                    "count": cnt,
                })

    return {
        "movies": sorted(active_movies, key=lambda x: (-x["count"], x["language_name"], x["platform_name"])),
        "series": sorted(active_series, key=lambda x: (-x["count"], x["language_name"], x["platform_name"])),
    }
