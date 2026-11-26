"""Read-only account resolution and capability preflight. Never publishes media."""
import time
import logging
from dataclasses import dataclass
from app.config.settings import settings
from app.services.instagram.client import InstagramClient

logger = logging.getLogger(__name__)
REQUIRED_SCOPES = {"pages_show_list", "pages_read_engagement", "instagram_basic", "instagram_content_publish"}

class OAuthFailure(Exception):
    def __init__(self, stage):
        self.stage = stage
        super().__init__(stage)

@dataclass
class VerifiedAccount:
    page_id: str
    instagram_id: str
    expires_at: int

PINNED_FACEBOOK_PAGE_ID = "1367686773098391"
PINNED_INSTAGRAM_ACCOUNT_ID = "17841422260781741"


def require_account_pins():
    # This integration is explicitly for OTTTracker's verified account pair.
    page = settings.META_FACEBOOK_PAGE_ID
    instagram = settings.META_EXPECTED_INSTAGRAM_ACCOUNT_ID
    if page != PINNED_FACEBOOK_PAGE_ID or instagram != PINNED_INSTAGRAM_ACCOUNT_ID:
        raise OAuthFailure("configuration")
    return page, instagram


def verify_account(client: InstagramClient, token: str) -> VerifiedAccount:
    configured, expected = require_account_pins()
    debug = client._request("GET", "/debug_token", params={
        "input_token": token, "access_token": settings.META_APP_ID + "|" + settings.META_APP_SECRET,
    }).get("data", {})
    now = int(time.time())
    expiry = debug.get("expires_at", 0)
    if not debug.get("is_valid") or not isinstance(expiry, int) or expiry <= now:
        raise OAuthFailure("token_expired")
    if str(debug.get("app_id")) != settings.META_APP_ID:
        raise OAuthFailure("token_app_mismatch")
    data_expiry = debug.get("data_access_expires_at", 0)
    if data_expiry and data_expiry <= now:
        raise OAuthFailure("token_expired")
    granted = {p.get("permission") for p in client._request("GET", "/me/permissions").get("data", []) if p.get("status") == "granted"}
    if not REQUIRED_SCOPES <= granted or not REQUIRED_SCOPES <= set(debug.get("scopes", [])):
        raise OAuthFailure("insufficient_permissions")
    result = client.get_user_accounts()
    candidates = []
    seen = set()
    for _ in range(100):
        candidates.extend(p for p in result.get("data", []) if (p.get("instagram_business_account") or {}).get("id"))
        cursor = result.get("paging", {}).get("cursors", {}).get("after")
        if not result.get("paging", {}).get("next"):
            break
        if not cursor or cursor in seen:
            raise OAuthFailure("page_enumeration")
        seen.add(cursor)
        result = client._request("GET", "/me/accounts", params={"fields": "id,name,instagram_business_account", "limit": 100, "after": cursor})
    else:
        raise OAuthFailure("page_enumeration")
    logger.info("Instagram OAuth discovery: linked_pages=%d configured_page=%s", len(candidates), bool(configured))
    page_id = configured
    page = client._request("GET", "/" + page_id, params={"fields": "id,name,instagram_business_account"})
    ig_id = str((page.get("instagram_business_account") or {}).get("id") or "")
    if str(page.get("id")) != page_id or not ig_id.isdecimal() or (expected and expected != ig_id):
        raise OAuthFailure("account_mismatch")
    for grant in debug.get("granular_scopes", []):
        targets = grant.get("target_ids")
        if grant.get("scope") in REQUIRED_SCOPES and targets is not None and not {page_id, ig_id}.intersection(map(str, targets)):
            raise OAuthFailure("insufficient_permissions")
    account = client._request("GET", "/" + ig_id, params={"fields": "id,username"})
    if str(account.get("id")) != ig_id:
        raise OAuthFailure("account_mismatch")
    # Read-only publishing permission probe; does not prove a future media publish will succeed.
    limit = client._request("GET", "/" + ig_id + "/content_publishing_limit", params={"fields": "quota_usage,config"})
    if not limit.get("data"):
        raise OAuthFailure("capability_check")
    return VerifiedAccount(page_id, ig_id, min(expiry, data_expiry) if data_expiry else expiry)
