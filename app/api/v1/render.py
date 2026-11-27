from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import json
import re
import urllib.parse
from html import escape
from pathlib import Path
from datetime import date, datetime

from app.database.connection import get_db
from app.config.settings import settings

router = APIRouter()

SITE_URL = settings.SITE_URL.rstrip("/")
SITE_NAME = "OTT Tracker"

BOT_UA_PATTERN = re.compile(
    r"(googlebot|google-inspectiontool|bingbot|slurp|duckduckbot|baiduspider|yandexbot|sogou|pinterestbot|facebookexternalhit|twitterbot|linkedinbot|whatsapp|telegrambot|applebot|amazonbot|mj12bot|ahrefsbot|semrushbot|shapbot|bytespider|kirimai|youindex|cocrawler)",
    re.IGNORECASE,
)


class _JSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, (datetime, date)):
            return o.isoformat()
        return super().default(o)


def _safe_json(obj: dict | list) -> str:
    value = json.dumps(obj, cls=_JSONEncoder)
    return (
        value
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )


def _meta(name: str, content: str) -> str:
    escaped = (
        content.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
    if name.startswith("og:") or name.startswith("twitter:"):
        return f'<meta property="{name}" content="{escaped}">'
    return f'<meta name="{name}" content="{escaped}">'


def _render_html(
    title: str,
    description: str,
    image: str | None,
    canonical_path: str,
    json_ld: list[dict] | dict | None,
    noindex: bool = False,
    bot_detected: bool = False,
    body_html: str = "",
) -> str:
    full_title = (
        f"{title} | {SITE_NAME}"
        if title and title != "OTT Tracker"
        else f"{SITE_NAME} - Movies & OTT Releases Worldwide"
    )
    canonical = f"{SITE_URL}{canonical_path}"

    parts: list[str] = []
    parts.append("<!DOCTYPE html>")
    parts.append('<html lang="en">')
    parts.append("<head>")
    parts.append('<meta charset="utf-8">')
    parts.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    parts.append(f"<title>{escape(full_title)}</title>")
    parts.append(_meta("description", description))
    parts.append(_meta("og:title", full_title))
    parts.append(_meta("og:description", description))
    parts.append(_meta("og:type", "website"))
    parts.append(_meta("og:url", canonical))
    parts.append(_meta("og:site_name", SITE_NAME))
    parts.append(_meta("og:locale", "en_IN"))
    parts.append(_meta("twitter:card", "summary_large_image" if image else "summary"))
    parts.append(_meta("twitter:title", full_title))
    parts.append(_meta("twitter:description", description))

    robots_value = "noindex,follow" if (noindex or not bot_detected) else "index,follow"
    parts.append(_meta("robots", robots_value))

    if image:
        parts.append(_meta("og:image", image))
        parts.append(_meta("twitter:image", image))

    parts.append(f'<link rel="canonical" href="{escape(canonical, quote=True)}">')

    if json_ld:
        entries = [json_ld] if isinstance(json_ld, dict) else json_ld
        for entry in entries:
            if entry:
                parts.append(
                    f"<script type=\"application/ld+json\">{_safe_json(entry)}</script>"
                )

    parts.append("</head>")
    parts.append("<body>")
    parts.append(f"<main><h1>{escape(title or SITE_NAME)}</h1>")
    parts.append(f"<p>{escape(description)}</p>")
    parts.append(body_html)
    parts.append('<nav aria-label="Public pages"><a href="/">Home</a> '
                 '<a href="/discover">Discover movies</a> '
                 '<a href="/ott">OTT releases</a> '
                 '<a href="/methodology">Methodology</a></nav></main>')
    parts.append("</body>")
    parts.append("</html>")
    return "\n".join(parts)


def _build_breadcrumb_json_ld(crumbs: list[dict]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": crumb["name"],
                "item": f"{SITE_URL}{crumb['path']}",
            }
            for i, crumb in enumerate(crumbs)
        ],
    }


def _img_url(path: str | None) -> str | None:
    if not path:
        return None
    if path.startswith("http"):
        return path
    return f"https://image.tmdb.org/t/p/original{path}"


def _credit_links(label: str, credits: list[dict]) -> str:
    if not credits:
        return ""
    items = []
    for credit in credits:
        name = escape(credit["name"])
        person_id = credit.get("person_id")
        if person_id is not None:
            name = f'<a href="/people/{int(person_id)}">{name}</a>'
        items.append(f"<li>{name}</li>")
    return f"<h2>{escape(label)}</h2><ul>{''.join(items)}</ul>"


def _filmography_html(credits: list[dict]) -> str:
    items = []
    for credit in credits:
        movie = credit["movie"]
        details = []
        released = movie.get("release_date")
        if released:
            details.append(str(released)[:4])
        role = credit.get("job") or credit.get("department")
        if role:
            details.append(str(role))
        if credit.get("character"):
            details.append(str(credit["character"]))
        context = " — " + escape(" · ".join(details)) if details else ""
        items.append(f'<li><a href="/movies/{int(movie["id"])}">{escape(movie["title"])}</a>{context}</li>')
    return "<h2>Filmography</h2><ul>" + "".join(items) + "</ul>"


async def _extract_path(request: Request) -> str:
    # First check query params (e.g. GET /_render?path=/movies/...)
    query_path = request.query_params.get("path")
    if query_path:
        return query_path

    content_type = request.headers.get("content-type", "")
    if "application/x-www-form-urlencoded" in content_type:
        body = await request.body()
        parsed = urllib.parse.parse_qs(body.decode("utf-8"))
        paths = parsed.get("path", [])
        if paths:
            return paths[0]
    elif "application/json" in content_type:
        body = await request.body()
        try:
            data = json.loads(body)
            return data.get("path", "")
        except (json.JSONDecodeError, TypeError):
            pass
    return ""


@router.api_route("/_render", response_class=HTMLResponse, methods=["GET", "POST"])
async def render_for_crawler(
    request: Request,
    db: Session = Depends(get_db),
):
    html = await _render_for_crawler(request, db)
    # Match the SPA's existing exclusion of query-string variations. Nginx
    # forwards the original query separately, keeping the canonical path clean.
    if request.headers.get("x-ott-original-query") or request.url.query:
        html = html.replace('<meta name="robots" content="index,follow">',
                            '<meta name="robots" content="noindex,follow">', 1)
    return html


def _render_hub(
    media_type: str,
    hub_slug: str,
    canonical_path: str,
    db: Session,
    bot_detected: bool,
) -> str:
    from app.seo.hubs import get_hub_data

    hub = get_hub_data(
        db,
        media_type=media_type,
        hub_slug=hub_slug,
        page=1,
        page_size=24,
        sort="popularity",
    )
    if not hub:
        raise HTTPException(404, f"Hub '{hub_slug}' for {media_type} not found")

    title = hub["seo"]["title"]
    description = hub["seo"]["description"]

    # ItemList JSON-LD
    item_list_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": title,
        "description": description,
        "numberOfItems": hub["total_count"],
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "url": f"{SITE_URL}/{media_type}/{item['id']}",
                "name": item.get("title") or item.get("name"),
            }
            for i, item in enumerate(hub["items"])
        ],
    }

    # FAQPage JSON-LD
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f["answer"],
                },
            }
            for f in hub["faq"]
        ],
    }

    # BreadcrumbList JSON-LD
    breadcrumb_ld = _build_breadcrumb_json_ld([
        {"name": "Home", "path": "/"},
        {"name": "Movies" if media_type == "movies" else "Series", "path": f"/{media_type}"},
        {"name": hub["platform"]["name"], "path": f"/{'ott' if media_type == 'movies' else 'series/ott'}/{hub['platform']['slug']}"},
        {"name": f"{hub['language']['name']} on {hub['platform']['name']}", "path": canonical_path},
    ])

    # Body HTML
    list_items = "".join(
        f'<li><a href="/{media_type}/{item["id"]}">{escape(item.get("title") or item.get("name") or "")}</a></li>'
        for item in hub["items"]
    )
    faq_html = "".join(
        f'<div class="faq-item"><h3>{escape(f["question"])}</h3><p>{escape(f["answer"])}</p></div>'
        for f in hub["faq"]
    )
    body_html = (
        f'<section class="hub-listing"><h2>Verified Available Titles ({hub["total_count"]})</h2>'
        f'<ul>{list_items}</ul></section>'
        f'<section class="hub-faq"><h2>Frequently Asked Questions</h2>{faq_html}</section>'
    )

    first_image = None
    if hub["items"] and hub["items"][0].get("poster_path"):
        first_image = _img_url(hub["items"][0]["poster_path"])

    return _render_html(
        title=title,
        description=description,
        image=first_image,
        canonical_path=canonical_path,
        json_ld=[item_list_ld, faq_ld, breadcrumb_ld],
        noindex=False,
        bot_detected=bot_detected,
        body_html=body_html,
    )


async def _render_for_crawler(request: Request, db: Session):
    from app.api.v1.public import (
        movie_detail,
        person_detail,
    )
    from app.services.languages import language_name

    path = await _extract_path(request)
    user_agent = request.headers.get("user-agent", "")
    bot_detected = bool(BOT_UA_PATTERN.search(user_agent))

    if not path:
        raise HTTPException(400, "path is required")

    path = path.strip()
    canonical_path = path
    parts = path.strip("/").split("/")
    parts = [p for p in parts if p]
    if parts and parts[0] == "readers-corner":
        from app.services.reader_seo import render_reader
        return render_reader(parts, db, bot_detected)

    public_pages = json.loads((Path(__file__).parents[2] / "seo" / "public_pages.json").read_text(encoding="utf-8"))
    if path in public_pages:
        page = public_pages[path]
        return _render_html(page["title"], page["description"], None, path, None,
                            bot_detected=bot_detected,
                            body_html="".join(f"<p>{escape(text)}</p>" for text in page["paragraphs"]))

    if parts == ["updates"]:
        from app.api.v1.public import updates
        data = updates(page=1, page_size=12, db=db)
        links = "".join(f'<li><a href="/updates/{urllib.parse.quote(item["slug"], safe="")}">{escape(item["title"])}</a></li>' for item in data["items"])
        return _render_html("OTT Updates", "Reviewed movie and OTT release updates.", None, "/updates", None,
                            bot_detected=bot_detected, body_html=f"<ul>{links}</ul>")
    if len(parts) == 2 and parts[0] == "updates":
        from app.api.v1.public import update_article
        article = update_article(parts[1], db=db)
        return _render_html(article["seo_title"] or article["title"], article["seo_description"] or article["summary"],
                            article["hero_image"], path, None, noindex=not article["is_indexable"],
                            bot_detected=bot_detected,
                            body_html="".join(f"<p>{escape(text)}</p>" for text in article["body"].split("\n\n")))

    # --- Programmatic SEO Hub or Movie detail: /movies/{slug_or_id} ---
    if len(parts) >= 2 and parts[0] == "movies":
        slug_or_id = parts[1]
        if "-on-" in slug_or_id:
            return _render_hub("movies", slug_or_id, canonical_path, db, bot_detected)

        try:
            movie_id = int(re.sub(r"[^0-9]", "", slug_or_id))
        except ValueError:
            raise HTTPException(404, "Invalid movie ID")

        try:
            detail = movie_detail(movie_id, db=db)
        except HTTPException:
            raise

        movie_data = detail["movie"]
        description = movie_data.get("overview") or (
            f"Details and OTT availability for {movie_data['title']}."
        )
        image_url = _img_url(movie_data.get("backdrop_path") or movie_data.get("poster_path"))

        movie_ld = {
            "@context": "https://schema.org",
            "@type": "Movie",
            "name": movie_data["title"],
        }
        if movie_data.get("original_title"):
            movie_ld["alternateName"] = movie_data["original_title"]
        if movie_data.get("overview"):
            movie_ld["description"] = movie_data["overview"]
        if movie_data.get("release_date"):
            movie_ld["dateCreated"] = movie_data["release_date"]
        if movie_data.get("poster_path"):
            movie_ld["image"] = _img_url(movie_data["poster_path"])
        if movie_data.get("runtime_minutes"):
            movie_ld["duration"] = f"PT{movie_data['runtime_minutes']}M"
        if movie_data.get("rating") is not None:
            movie_ld["aggregateRating"] = {
                "@type": "AggregateRating",
                "ratingValue": movie_data["rating"],
                "ratingCount": movie_data.get("vote_count") or 0,
                "bestRating": 10,
                "author": {"@type": "Organization", "name": "IMDb"},
            }

        # WatchAction per verified Indian OTT provider
        from app.models.ott_availability import OttAvailability
        from app.services.ott_providers import PUBLIC_OTT_STATES
        from sqlalchemy import func

        ott_rows = (
            db.query(OttAvailability)
            .filter(
                OttAvailability.movie_id == movie_id,
                func.upper(OttAvailability.country) == "IN",
                OttAvailability.status.in_(PUBLIC_OTT_STATES),
            )
            .all()
        )
        watch_actions = []
        for ott in ott_rows:
            watch_actions.append({
                "@type": "WatchAction",
                "target": ott.source_url or f"{SITE_URL}/movies/{movie_id}",
                "actionPlatform": [
                    "http://schema.org/DesktopWebPlatform",
                    "http://schema.org/MobileWebPlatform",
                ],
                "provider": {
                    "@type": "Organization",
                    "name": ott.provider,
                },
            })
        if watch_actions:
            movie_ld["potentialAction"] = watch_actions

        cast = detail.get("cast", [])
        directors = detail.get("crew_by_role", {}).get("director", [])
        if cast:
            movie_ld["actor"] = [
                {"@type": "Person", "name": item["name"]} for item in cast[:10]
            ]
        if directors:
            movie_ld["director"] = [
                {"@type": "Person", "name": item["name"]} for item in directors
            ]

        trailer = detail.get("trailer")
        if trailer and trailer.get("video_key"):
            movie_ld["video"] = {
                "@type": "VideoObject",
                "name": trailer.get("name") or f"{movie_data['title']} Trailer",
                "description": movie_data.get("overview") or f"Official trailer for {movie_data['title']}.",
                "uploadDate": str(trailer["published_at"])[:10] if trailer.get("published_at") else None,
                "thumbnailUrl": f"https://i.ytimg.com/vi/{trailer['video_key']}/hqdefault.jpg",
                "embedUrl": trailer.get("embed_url"),
            }

        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": "Movies", "path": "/discover"},
            {"name": movie_data["title"], "path": canonical_path},
        ])

        return _render_html(
            title=movie_data["title"],
            description=description,
            image=image_url,
            canonical_path=canonical_path,
            json_ld=[movie_ld, breadcrumb],
            body_html="".join(
                f"<p>{escape(label)}: {escape(str(value))}</p>"
                for label, value in (
                    ("Release date", movie_data.get("release_date")),
                    ("Runtime in minutes", movie_data.get("runtime_minutes")),
                    ("Original language", movie_data.get("original_language_name") or movie_data.get("language_name")),
                    ("Genres", ", ".join(movie_data.get("genres") or [])),
                ) if value
            ) + _credit_links("Cast", cast[:10]) + _credit_links("Directors", directors),
            noindex=False,
            bot_detected=bot_detected,
        )

    # --- Programmatic SEO Hub or TV Series detail: /series/{slug_or_id} ---
    if len(parts) >= 2 and parts[0] == "series":
        slug_or_id = parts[1]
        if "-on-" in slug_or_id:
            return _render_hub("series", slug_or_id, canonical_path, db, bot_detected)

        try:
            series_id = int(re.sub(r"[^0-9]", "", slug_or_id))
        except ValueError:
            raise HTTPException(404, "Invalid series ID")

        from app.repositories.series_repository import get_show, availability

        show = get_show(db, series_id)
        if not show or getattr(show, "status", None) == "HIDDEN":
            raise HTTPException(404, "Series not found")

        show_avail = availability(db, series_id, country="IN", coverage="standard")
        offers = show_avail.get("offers", []) if isinstance(show_avail, dict) else []

        description = show.overview or f"Details and streaming availability for {show.name}."
        image_url = _img_url(show.backdrop_path or show.poster_path)

        series_ld = {
            "@context": "https://schema.org",
            "@type": "TVSeries",
            "name": show.name,
        }
        if show.original_name:
            series_ld["alternateName"] = show.original_name
        if show.overview:
            series_ld["description"] = show.overview
        if show.first_air_date:
            series_ld["dateCreated"] = str(show.first_air_date)
            series_ld["startDate"] = str(show.first_air_date)
        if show.poster_path:
            series_ld["image"] = _img_url(show.poster_path)
        if getattr(show, "number_of_seasons", None):
            series_ld["numberOfSeasons"] = show.number_of_seasons
        if getattr(show, "number_of_episodes", None):
            series_ld["numberOfEpisodes"] = show.number_of_episodes
        if getattr(show, "vote_average", None) is not None and (getattr(show, "vote_count", 0) or 0) > 0:
            series_ld["aggregateRating"] = {
                "@type": "AggregateRating",
                "ratingValue": round(float(show.vote_average), 1),
                "ratingCount": show.vote_count,
                "bestRating": 10,
            }

        watch_actions = []
        for o in offers:
            p = o.get("provider", {})
            p_name = p.get("name") if isinstance(p, dict) else None
            if p_name:
                watch_actions.append({
                    "@type": "WatchAction",
                    "target": f"{SITE_URL}/series/{show.id}",
                    "actionPlatform": [
                        "http://schema.org/DesktopWebPlatform",
                        "http://schema.org/MobileWebPlatform",
                    ],
                    "provider": {
                        "@type": "Organization",
                        "name": p_name,
                    },
                })
        if watch_actions:
            series_ld["potentialAction"] = watch_actions

        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": "Series", "path": "/series"},
            {"name": show.name, "path": canonical_path},
        ])

        body_html = "".join(
            f"<p>{escape(label)}: {escape(str(value))}</p>"
            for label, value in (
                ("First air date", show.first_air_date),
                ("Seasons", getattr(show, "number_of_seasons", None)),
                ("Episodes", getattr(show, "number_of_episodes", None)),
                ("Original language", getattr(show, "original_language", None)),
                ("Status", getattr(show, "status", None)),
            ) if value
        )
        if offers:
            prov_names = ", ".join(
                o.get("provider", {}).get("name", "")
                for o in offers
                if isinstance(o.get("provider"), dict) and o.get("provider", {}).get("name")
            )
            if prov_names:
                body_html += f"<p>Streaming on: {escape(prov_names)}</p>"

        return _render_html(
            title=show.name,
            description=description,
            image=image_url,
            canonical_path=canonical_path,
            json_ld=[series_ld, breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
            body_html=body_html,
        )


    # --- Person detail: /people/{id} ---
    if len(parts) >= 2 and parts[0] == "people":
        person_id_str = parts[1]
        try:
            person_id = int(re.sub(r"[^0-9]", "", person_id_str))
        except ValueError:
            raise HTTPException(404, "Invalid person ID")

        try:
            detail = person_detail(person_id, db=db)
        except HTTPException:
            raise

        indexable = detail["seo_indexable"]
        image_url = _img_url(detail.get("profile_path"))
        description = detail.get("biography") or f"{detail['name']} filmography and movie credits."

        person_ld = {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": detail["name"],
        }
        if detail.get("profile_path"):
            person_ld["image"] = image_url
        if detail.get("department"):
            person_ld["jobTitle"] = detail["department"]
        if detail.get("birthday"):
            person_ld["birthDate"] = detail["birthday"]
        if detail.get("place_of_birth"):
            person_ld["birthPlace"] = detail["place_of_birth"]
        if detail.get("imdb_url"):
            person_ld["sameAs"] = [detail["imdb_url"]]

        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": detail["name"], "path": canonical_path},
        ])

        return _render_html(
            title=detail["name"],
            description=description,
            image=image_url,
            canonical_path=canonical_path,
            json_ld=[person_ld, breadcrumb],
            body_html=_filmography_html(detail.get("filmography", [])),
            noindex=not indexable,
            bot_detected=bot_detected,
        )

    # --- Genre browse: /genres/{slug} ---
    if len(parts) >= 2 and parts[0] == "genres":
        slug = parts[1]
        display_name = slug.replace("-", " ").title()
        description = f"Browse {display_name} movies, release information and verified India OTT availability."
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": f"{display_name} movies", "path": canonical_path},
        ])
        return _render_html(
            title=f"{display_name} movies",
            description=description,
            image=None,
            canonical_path=canonical_path,
            json_ld=[breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    # --- Language browse: /languages/{code} ---
    if len(parts) >= 2 and parts[0] == "languages":
        code = parts[1]
        display_name = language_name(code) or code
        description = f"Browse {display_name} movies, release information and verified India OTT availability."
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": f"{display_name} movies", "path": canonical_path},
        ])
        return _render_html(
            title=f"{display_name} movies",
            description=description,
            image=None,
            canonical_path=canonical_path,
            json_ld=[breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    # --- OTT platform: /ott/{platform} ---
    if len(parts) >= 2 and parts[0] == "ott":
        platform_slug = parts[1]
        display_name = platform_slug.replace("-", " ").title()
        description = f"Browse {display_name} movies and OTT releases available across global and regional streaming markets."
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": "OTT", "path": "/ott"},
            {"name": display_name, "path": canonical_path},
        ])
        return _render_html(
            title=f"{display_name} movies",
            description=description,
            image=None,
            canonical_path=canonical_path,
            json_ld=[breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    # --- Calendar: /calendar/{period} ---
    if len(parts) >= 2 and parts[0] == "calendar":
        period = parts[1]
        display_name = period.replace("-", " ")
        description = f"Browse {display_name} movie and OTT releases worldwide by date and language."
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": "Release calendar", "path": "/calendar/this-week"},
            {"name": display_name, "path": canonical_path},
        ])
        return _render_html(
            title=f"Releases {display_name}",
            description=description,
            image=None,
            canonical_path=canonical_path,
            json_ld=[breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    # --- Top-level pages ---
    if len(parts) == 0:
        # Root path "/" — homepage
        website_ld = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "OTT Tracker",
            "description": "Discover movies from India and around the world across theaters and streaming platforms.",
            "url": SITE_URL,
            "potentialAction": {
                "@type": "SearchAction",
                "target": f"{SITE_URL}/search?q={{search_term_string}}",
                "query-input": "required name=search_term_string",
            },
        }
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
        ])
        return _render_html(
            title="OTT Tracker",
            description="OTT Tracker — Discover popular, upcoming and recently released movies across theaters and streaming platforms worldwide, with release dates, ratings, trailers and verified OTT availability.",
            image=None,
            canonical_path="/",
            json_ld=[website_ld, breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    if len(parts) == 1 and parts[0] in ("discover", "search", "ott", "calendar"):
        route_map = {
            "discover": ("Discover", "Discover movies and OTT releases worldwide."),
            "search": ("Search", "Search movies, people, and OTT releases."),
            "ott": ("OTT releases", "Confirmed and currently available streaming information from canonical records."),
            "calendar": ("Release calendar", "Movie release calendar with theatrical and OTT dates."),
        }
        route_name, description = route_map[parts[0]]
        breadcrumb = _build_breadcrumb_json_ld([
            {"name": "Home", "path": "/"},
            {"name": route_name, "path": canonical_path},
        ])
        return _render_html(
            title=route_name,
            description=description,
            image=None,
            canonical_path=canonical_path,
            json_ld=[breadcrumb],
            noindex=False,
            bot_detected=bot_detected,
        )

    raise HTTPException(404, "Path not supported for rendering")
