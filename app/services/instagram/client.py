"""Instagram Graph API client."""

import logging
import httpx
from datetime import datetime, timezone

from app.config.settings import settings
from app.services.instagram.publishing_policy import require_publishing_authorization

logger = logging.getLogger(__name__)

GRAPH_API_BASE = f"https://graph.facebook.com/{settings.META_GRAPH_API_VERSION}"


class InstagramAPIError(Exception):
    """Raised when Instagram Graph API returns an error."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Instagram API {status_code}: {detail}")


class InstagramClient:
    """Low-level Meta/Instagram Graph API client."""

    def __init__(self, access_token: str) -> None:
        self.access_token = access_token

    def _request(self, method: str, path: str, params: dict = None, **kwargs) -> dict:
        url = f"{GRAPH_API_BASE}{path}"
        if params is None:
            params = {}
        auth_token = params.pop("access_token", self.access_token)
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = "Bearer " + auth_token
        
        try:
            response = httpx.request(method, url, params=params, headers=headers, timeout=30.0, **kwargs)
            if response.status_code >= 400:
                detail = "Meta request rejected"
                logger.error("Instagram API %s %s -> %s: %s", method, path, response.status_code, detail)
                raise InstagramAPIError(response.status_code, detail)
            return response.json()
        except httpx.HTTPError as exc:
            logger.error("Instagram HTTP error: %s", type(exc).__name__)
            raise

    def get_user_accounts(self) -> dict:
        """Get Facebook Pages the user manages to find linked Instagram accounts."""
        # Must have pages_show_list, pages_read_engagement, instagram_basic
        return self._request("GET", "/me/accounts", params={"fields": "id,name,instagram_business_account", "limit": 100})

    def create_media_container(self, instagram_account_id: str, image_url: str, caption: str, post_id: int | None = None) -> dict:
        """Create a media container for an image post."""
        require_publishing_authorization(post_id)
        # For a single image, media_type=IMAGE is implicit if just image_url is passed,
        # but to be explicit we don't need to specify unless it's video/carousel.
        params = {
            "image_url": image_url,
            "caption": caption[:2200],
        }
        return self._request("POST", f"/{instagram_account_id}/media", params=params)

    def check_container_status(self, container_id: str) -> dict:
        """Check the status of a media container."""
        return self._request("GET", f"/{container_id}", params={"fields": "status_code,status"})

    def publish_media(self, instagram_account_id: str, creation_id: str, post_id: int | None = None) -> dict:
        """Publish a finished media container."""
        require_publishing_authorization(post_id)
        params = {"creation_id": creation_id}
        return self._request("POST", f"/{instagram_account_id}/media_publish", params=params)

    def get_media_details(self, media_id: str) -> dict:
        """Get permalink and details for a published media."""
        return self._request("GET", f"/{media_id}", params={"fields": "id,permalink,shortcode"})

    def exchange_long_lived_token(self, client_id: str, client_secret: str) -> dict:
        """Exchange a short-lived token for a long-lived token (60 days)."""
        params = {
            "grant_type": "fb_exchange_token",
            "client_id": client_id,
            "client_secret": client_secret,
            "fb_exchange_token": self.access_token
        }
        return self._request("POST", "/oauth/access_token", data=params)
