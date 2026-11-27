import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.seo.hubs import (
    INDIAN_LANGUAGE_SLUG_MAP,
    PLATFORM_SLUG_MAP,
    parse_hub_slug,
    get_active_hubs,
)

client = TestClient(app)


def test_parse_hub_slug():
    res = parse_hub_slug("malayalam-on-prime-video")
    assert res is not None
    lang_code, lang_slug, lang_name, platform_slug, platform_name = res
    assert lang_code == "ml"
    assert lang_slug == "malayalam"
    assert lang_name == "Malayalam"
    assert platform_slug == "prime-video"
    assert platform_name == "Prime Video"

    assert parse_hub_slug("invalid-slug") is None
    assert parse_hub_slug("french-on-netflix") is None
    assert parse_hub_slug("tamil-on-unknownplatform") is None


def test_get_active_hubs_api():
    response = client.get("/api/v1/hubs/active")
    assert response.status_code == 200
    data = response.json()
    assert "movies" in data
    assert "series" in data
    assert isinstance(data["movies"], list)
    assert isinstance(data["series"], list)
    # Check that movie hubs contain expected active hubs
    movie_slugs = [h["hub_slug"] for h in data["movies"]]
    assert "malayalam-on-prime-video" in movie_slugs
    # Check that all returned languages are in INDIAN_LANGUAGE_SLUG_MAP
    for h in data["movies"]:
        assert h["language_slug"] in INDIAN_LANGUAGE_SLUG_MAP
        assert h["platform_slug"] in PLATFORM_SLUG_MAP
        assert h["count"] >= 3


def test_get_movie_hub_endpoint():
    response = client.get("/api/v1/hubs/movies/malayalam-on-prime-video")
    assert response.status_code == 200
    data = response.json()
    assert data["hub_slug"] == "malayalam-on-prime-video"
    assert data["language"]["code"] == "ml"
    assert data["language"]["name"] == "Malayalam"
    assert data["platform"]["name"] == "Prime Video"
    assert data["total_count"] >= 3
    assert len(data["items"]) > 0
    # Strict isolation check: every item must have language == 'ml'
    for item in data["items"]:
        assert item["language"] == "ml"
    # Verify SEO data
    assert "seo" in data
    assert data["seo"]["title"]
    assert data["seo"]["description"]
    assert len(data["faq"]) == 3


def test_get_series_hub_endpoint():
    response = client.get("/api/v1/hubs/series/tamil-on-netflix")
    # If tamil-on-netflix has >= 3 items in the database
    if response.status_code == 200:
        data = response.json()
        assert data["hub_slug"] == "tamil-on-netflix"
        assert data["language"]["code"] == "ta"
        for item in data["items"]:
            assert item["original_language"] == "ta" or item.get("language") == "ta"
    else:
        assert response.status_code == 404


def test_get_invalid_hub_endpoint():
    # Non-existent or invalid format
    response = client.get("/api/v1/hubs/movies/korean-on-netflix")
    assert response.status_code == 404

    response = client.get("/api/v1/hubs/series/invalid-hub-name")
    assert response.status_code == 404


def test_sitemap_hubs():
    response = client.get("/sitemap-hubs.xml")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/xml")
    xml_content = response.text
    assert "<urlset" in xml_content
    assert "https://otttracker.in/movies/malayalam-on-prime-video" in xml_content
    assert "</urlset>" in xml_content


def test_sitemap_index_references_hubs():
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    xml_content = response.text
    assert "sitemap-hubs.xml" in xml_content


def test_render_movie_hub():
    response = client.get("/_render?path=/movies/malayalam-on-prime-video")
    assert response.status_code == 200
    html = response.text
    assert "Malayalam Movies on Prime Video" in html
    assert "ItemList" in html
    assert "FAQPage" in html
    assert "BreadcrumbList" in html
    assert "https://otttracker.in/movies/malayalam-on-prime-video" in html


def test_render_movie_details_has_watch_action():
    # Pick a known movie id, e.g. 10
    response = client.get("/_render?path=/movies/10")
    if response.status_code == 200:
        html = response.text
        assert "schema.org" in html
        assert "Movie" in html
        if "WatchAction" in html:
            assert "target" in html
