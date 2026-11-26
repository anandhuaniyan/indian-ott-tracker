"""The OAuth-only release cannot drain any publication backlog."""
from unittest.mock import Mock
import pytest
from app.services.instagram.client import InstagramClient
from app.services.instagram.publishing import publish_instagram_post
from app.services.instagram.publishing_policy import InstagramPublishingDisabled


@pytest.mark.parametrize("number", range(24))
def test_backlog_cannot_publish_or_write_database(number, monkeypatch):
    request=Mock();monkeypatch.setattr(InstagramClient,"_request",request)
    db=Mock();post=Mock()
    with pytest.raises(InstagramPublishingDisabled):publish_instagram_post(post,"https://example.test/image.jpg",db)
    assert not db.mock_calls and not post.mock_calls
    request.assert_not_called()


@pytest.mark.parametrize("method,args",[
    ("create_media_container",("17841422260781741","https://example.test/image.jpg","caption")),
    ("publish_media",("17841422260781741","synthetic-container")),
])
def test_low_level_publish_paths_are_also_held(method,args,monkeypatch):
    request=Mock();monkeypatch.setattr(InstagramClient,"_request",request)
    with pytest.raises(InstagramPublishingDisabled):getattr(InstagramClient("synthetic-token"),method)(*args)
    request.assert_not_called()


def test_manual_endpoints_require_admin():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api.v1.instagram import router

    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    # Missing admin session -> 401
    res = client.post("/api/v1/instagram/candidate/12311")
    assert res.status_code == 401

    res = client.post("/api/v1/instagram/posts/1/publish")
    assert res.status_code == 401


def test_manual_publish_duplicate_protection_and_lock(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api.v1.instagram import router
    from app.core.session_auth import require_admin_session
    from app.database.connection import get_db
    from app.models.instagram import InstagramPost
    from app.config.settings import settings

    app = FastAPI()
    # Bypass admin check for unit test
    app.dependency_overrides[require_admin_session] = lambda: {"user_id": 1, "role": "admin"}
    app.include_router(router)
    client = TestClient(app)

    # 1. When publishing lock is active -> 423 Locked
    mock_db = Mock()
    app.dependency_overrides[get_db] = lambda: mock_db
    res = client.post("/api/v1/instagram/posts/1/publish", headers={"Origin": settings.SITE_URL})
    assert res.status_code == 423
    assert "locked" in res.json()["detail"].lower()

    # 2. When publishing lock is lifted, duplicate protection triggers:
    # If post.status == 'PUBLISHED' -> 409 Conflict
    monkeypatch.setattr("app.api.v1.instagram.require_publishing_authorization", lambda post_id=None: None)
    published_post = InstagramPost(id=1, movie_id=12311, platform="Prime Video", status="PUBLISHED", instagram_media_id="178999")
    mock_db.get.return_value = published_post
    res = client.post("/api/v1/instagram/posts/1/publish", headers={"Origin": settings.SITE_URL})
    assert res.status_code == 409
    assert "already been published" in res.json()["detail"]

    # If another post for the same movie and platform is already PUBLISHED -> 409 Conflict
    pending_post = InstagramPost(id=2, movie_id=12311, platform="Prime Video", status="READY_FOR_REVIEW", instagram_media_id=None)
    mock_db.get.return_value = pending_post
    duplicate_query = Mock()
    duplicate_query.filter.return_value.first.return_value = published_post
    mock_db.query.return_value = duplicate_query
    res = client.post("/api/v1/instagram/posts/2/publish", headers={"Origin": settings.SITE_URL})
    assert res.status_code == 409
    assert "already published" in res.json()["detail"]


def test_single_post_authorization_enforcement():
    from app.services.instagram import publishing_policy
    from app.services.instagram.publishing_policy import require_publishing_authorization, InstagramPublishingDisabled

    # Default: None -> fails closed for any post
    publishing_policy.APPROVED_SINGLE_POST_ID = None
    with pytest.raises(InstagramPublishingDisabled) as exc1:
        require_publishing_authorization(5)
    assert "globally locked" in str(exc1.value).lower()

    # Specifically authorize Post 5
    publishing_policy.APPROVED_SINGLE_POST_ID = 5
    # Post 5 passes
    require_publishing_authorization(5)

    # Post 2 fails
    with pytest.raises(InstagramPublishingDisabled) as exc2:
        require_publishing_authorization(2)
    assert "not authorized" in str(exc2.value).lower()

    # None fails
    with pytest.raises(InstagramPublishingDisabled):
        require_publishing_authorization(None)

    # Reset to None
    publishing_policy.APPROVED_SINGLE_POST_ID = None


def test_publish_instagram_post_mocked_success(monkeypatch):
    from types import SimpleNamespace
    from app.services.instagram import publishing_policy
    from app.services.instagram.publishing import publish_instagram_post
    from app.models.instagram import InstagramPost, InstagramOAuthToken
    from app.models.movie import Movie
    from app.models.ott_availability import OttAvailability
    from datetime import date

    publishing_policy.APPROVED_SINGLE_POST_ID = 5
    try:
        mock_movie = Mock(spec=Movie)
        mock_movie.id = 6316
        mock_movie.title = "Romanchakam"
        mock_movie.runtime_minutes = 140
        mock_movie.tagline = "Prema, Haasyam, Uthkanta"
        mock_movie.genres = [SimpleNamespace(name="Comedy"), SimpleNamespace(name="Romance")]

        mock_ott = Mock(spec=OttAvailability)
        mock_ott.provider = "Netflix"
        mock_ott.ott_release_date = date(2026, 10, 1)

        mock_token = Mock(spec=InstagramOAuthToken)
        mock_token.access_token = "valid-token"
        mock_token.instagram_account_id = "17841422260781741"

        mock_post = Mock(spec=InstagramPost)
        mock_post.id = 5
        mock_post.movie = mock_movie
        mock_post.platform = "Netflix"
        mock_post.ott_release_date = date(2026, 10, 1)
        mock_post.instagram_container_id = None
        mock_post.instagram_media_id = None
        mock_post.status = "READY_FOR_REVIEW"

        mock_db = Mock()
        mock_db.query.return_value.filter_by.return_value.first.return_value = mock_token
        mock_db.query.return_value.filter.return_value.first.return_value = mock_ott

        # Mock InstagramClient API calls
        monkeypatch.setattr(
            InstagramClient,
            "create_media_container",
            lambda self, instagram_account_id, image_url, caption, post_id=None: {"id": "container-123"},
        )
        monkeypatch.setattr(
            InstagramClient,
            "check_container_status",
            lambda self, container_id: {"status_code": "FINISHED", "status": "Finished"},
        )
        monkeypatch.setattr(
            InstagramClient,
            "publish_media",
            lambda self, instagram_account_id, creation_id, post_id=None: {"id": "media-456"},
        )
        monkeypatch.setattr(
            InstagramClient,
            "get_media_details",
            lambda self, media_id: {"id": "media-456", "permalink": "https://www.instagram.com/p/TEST12345/"},
        )

        success = publish_instagram_post(mock_post, "https://otttracker.in/media/instagram/6316_romanchakam_instagram.jpg", mock_db)
        assert success is True
        assert mock_post.status == "PUBLISHED"
        assert mock_post.instagram_media_id == "media-456"
        assert mock_post.permalink == "https://www.instagram.com/p/TEST12345/"
        assert mock_post.error is None
    finally:
        publishing_policy.APPROVED_SINGLE_POST_ID = None


def test_publish_instagram_post_container_error(monkeypatch):
    from app.services.instagram import publishing_policy
    from app.services.instagram.publishing import publish_instagram_post
    from app.models.instagram import InstagramPost, InstagramOAuthToken
    from app.models.movie import Movie
    from app.models.ott_availability import OttAvailability
    from datetime import date

    publishing_policy.APPROVED_SINGLE_POST_ID = 5
    try:
        mock_movie = Mock(spec=Movie)
        mock_movie.id = 6316
        mock_movie.title = "Romanchakam"
        mock_movie.runtime_minutes = 140
        mock_movie.tagline = None
        mock_movie.genres = []

        mock_ott = Mock(spec=OttAvailability)
        mock_ott.provider = "Netflix"
        mock_ott.ott_release_date = date(2026, 10, 1)

        mock_token = Mock(spec=InstagramOAuthToken)
        mock_token.access_token = "valid-token"
        mock_token.instagram_account_id = "17841422260781741"

        mock_post = Mock(spec=InstagramPost)
        mock_post.id = 5
        mock_post.movie = mock_movie
        mock_post.platform = "Netflix"
        mock_post.ott_release_date = date(2026, 10, 1)
        mock_post.instagram_container_id = None
        mock_post.status = "READY_FOR_REVIEW"

        mock_db = Mock()
        mock_db.query.return_value.filter_by.return_value.first.return_value = mock_token
        mock_db.query.return_value.filter.return_value.first.return_value = mock_ott

        monkeypatch.setattr(
            InstagramClient,
            "create_media_container",
            lambda self, instagram_account_id, image_url, caption, post_id=None: {"id": "container-err"},
        )
        monkeypatch.setattr(
            InstagramClient,
            "check_container_status",
            lambda self, container_id: {"status_code": "ERROR", "status": "Image download failed"},
        )

        success = publish_instagram_post(mock_post, "https://otttracker.in/media/instagram/test.jpg", mock_db)
        assert success is False
        assert mock_post.status == "FAILED"
        assert "Image download failed" in mock_post.error
    finally:
        publishing_policy.APPROVED_SINGLE_POST_ID = None


def test_publish_instagram_post_timeout(monkeypatch):
    from app.services.instagram import publishing_policy
    from app.services.instagram.publishing import publish_instagram_post
    from app.models.instagram import InstagramPost, InstagramOAuthToken
    from app.models.movie import Movie
    from app.models.ott_availability import OttAvailability
    from datetime import date

    publishing_policy.APPROVED_SINGLE_POST_ID = 5
    try:
        mock_movie = Mock(spec=Movie, id=6316, title="Romanchakam", runtime_minutes=140, tagline=None, genres=[])
        mock_ott = Mock(spec=OttAvailability, provider="Netflix", ott_release_date=date(2026, 10, 1))
        mock_token = Mock(spec=InstagramOAuthToken, access_token="valid-token", instagram_account_id="17841422260781741")
        mock_post = Mock(spec=InstagramPost, id=5, movie=mock_movie, platform="Netflix", ott_release_date=date(2026, 10, 1), instagram_container_id=None, status="READY_FOR_REVIEW")
        mock_db = Mock()
        mock_db.query.return_value.filter_by.return_value.first.return_value = mock_token
        mock_db.query.return_value.filter.return_value.first.return_value = mock_ott

        # Avoid real sleep in test
        monkeypatch.setattr("time.sleep", lambda s: None)
        monkeypatch.setattr(InstagramClient, "create_media_container", lambda self, *args, **kwargs: {"id": "container-timeout"})
        monkeypatch.setattr(InstagramClient, "check_container_status", lambda self, *args, **kwargs: {"status_code": "IN_PROGRESS", "status": "In progress"})

        success = publish_instagram_post(mock_post, "https://otttracker.in/media/instagram/test.jpg", mock_db)
        assert success is False
        assert mock_post.status == "FAILED"
        assert "timed out" in mock_post.error
    finally:
        publishing_policy.APPROVED_SINGLE_POST_ID = None


def test_format_caption_fixes():
    from app.services.instagram.publishing import format_caption
    from types import SimpleNamespace
    from datetime import date

    movie = SimpleNamespace(
        id=6316,
        title="Romanchakam",
        tagline="Prema, Haasyam, Uthkanta",
        runtime_minutes=140,
        genres=[SimpleNamespace(name="Comedy"), SimpleNamespace(name="Romance")],
    )
    ott = SimpleNamespace(
        provider="Netflix",
        ott_release_date=date(2026, 10, 1),
    )

    caption = format_caption(movie, ott)
    assert "https://otttracker.in/movies/6316" in caption
    assert "140 mins" in caption
    assert "Romanchakam" in caption
    assert "Netflix" in caption
    assert "#OTTTracker" in caption



