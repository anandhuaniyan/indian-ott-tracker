"""Meta Graph API Client for Instagram Publishing."""

from __future__ import annotations

import logging
import time
from typing import Any
import httpx

from app.instagram.config import GRAPH_API_BASE, DEFAULT_ACCESS_TOKEN, DEFAULT_INSTAGRAM_ACCOUNT_ID

logger = logging.getLogger(__name__)


class InstagramPublishError(Exception):
    """Raised when an error occurs during Instagram publishing."""
    pass


class InstagramPublisher:
    """Publishes images to Instagram using the official Meta Graph API."""

    def __init__(
        self,
        access_token: str = DEFAULT_ACCESS_TOKEN,
        instagram_account_id: str = DEFAULT_INSTAGRAM_ACCOUNT_ID,
    ) -> None:
        self.access_token = access_token
        self.instagram_account_id = instagram_account_id

    def check_quota(self) -> dict[str, Any]:
        """Check current Instagram content publishing quota usage."""
        url = f"{GRAPH_API_BASE}/{self.instagram_account_id}/content_publishing_limit"
        params = {"fields": "config,quota_usage", "access_token": self.access_token}
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            items = data.get("data", [])
            return items[0] if items else {}

    def publish_image(self, image_url: str, caption: str) -> dict[str, str]:
        """Publish a single image to Instagram feed via Meta Graph API.

        Returns:
            dict containing:
                - instagram_container_id
                - instagram_media_id
                - permalink
                - shortcode
        """
        with httpx.Client(timeout=30.0) as client:
            # Step 1: Create media container
            create_url = f"{GRAPH_API_BASE}/{self.instagram_account_id}/media"
            create_params = {
                "image_url": image_url,
                "caption": caption[:2200],
                "access_token": self.access_token,
            }
            logger.info("Creating Instagram media container for %s...", image_url)
            resp = client.post(create_url, params=create_params)
            if resp.status_code >= 400:
                raise InstagramPublishError(f"Failed to create media container: {resp.status_code} {resp.text}")

            container_data = resp.json()
            container_id = container_data.get("id")
            if not container_id:
                raise InstagramPublishError(f"No container ID returned: {container_data}")

            logger.info("Media container created: %s. Polling container status...", container_id)

            # Step 2: Poll container status
            status_url = f"{GRAPH_API_BASE}/{container_id}"
            status_params = {"fields": "status_code,status", "access_token": self.access_token}
            is_ready = False
            for attempt in range(12):
                time.sleep(3)
                stat_resp = client.get(status_url, params=status_params)
                if stat_resp.status_code == 200:
                    stat_json = stat_resp.json()
                    status_code = stat_json.get("status_code")
                    if status_code == "FINISHED":
                        is_ready = True
                        break
                    elif status_code == "ERROR":
                        raise InstagramPublishError(f"Container processing error: {stat_json}")
                logger.debug("Container poll attempt %d: status=%s", attempt + 1, stat_resp.text)

            if not is_ready:
                raise InstagramPublishError(f"Container {container_id} timed out before reaching FINISHED status.")

            # Step 3: Publish container
            pub_url = f"{GRAPH_API_BASE}/{self.instagram_account_id}/media_publish"
            pub_params = {"creation_id": container_id, "access_token": self.access_token}
            logger.info("Publishing media container %s...", container_id)
            pub_resp = client.post(pub_url, params=pub_params)
            if pub_resp.status_code >= 400:
                raise InstagramPublishError(f"Failed to publish media: {pub_resp.status_code} {pub_resp.text}")

            pub_data = pub_resp.json()
            media_id = pub_data.get("id")
            if not media_id:
                raise InstagramPublishError(f"No media ID returned from publish: {pub_data}")

            # Step 4: Retrieve permalink details
            details_url = f"{GRAPH_API_BASE}/{media_id}"
            det_params = {"fields": "id,permalink,shortcode", "access_token": self.access_token}
            det_resp = client.get(details_url, params=det_params)
            det_data = det_resp.json() if det_resp.status_code == 200 else {}

            permalink = det_data.get("permalink", f"https://www.instagram.com/p/{det_data.get('shortcode', '')}")
            logger.info("Successfully published to Instagram: %s", permalink)

            return {
                "instagram_container_id": str(container_id),
                "instagram_media_id": str(media_id),
                "permalink": permalink,
                "shortcode": det_data.get("shortcode", ""),
            }
