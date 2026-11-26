"""Instagram Admin API."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session, selectinload
from typing import Optional
from urllib.parse import urlencode
import httpx
from datetime import datetime, timezone
import logging
from app.services.instagram.oauth import OAuthFailure, REQUIRED_SCOPES, verify_account, require_account_pins
from app.services.instagram.oauth_state import create_state, validate_state, BINDING_COOKIE, STATE_TTL_SECONDS

from app.core.session_auth import require_admin_session, require_same_origin
from app.database.connection import get_db
from app.config.settings import settings
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.instagram.client import InstagramClient
from app.services.instagram.publishing import publish_instagram_post, create_post_candidate
from app.services.instagram.publishing_policy import require_publishing_authorization, InstagramPublishingDisabled

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/instagram",
    tags=["Instagram"],
    dependencies=[Depends(require_same_origin)],
)


CONNECT_CSS = """body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #0f172a;
  color: #f8fafc;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  margin: 0;
  padding: 1.5rem;
}
.card {
  background: #1e293b;
  border: 1px solid #334155;
  border-radius: 12px;
  padding: 2.25rem;
  max-width: 440px;
  width: 100%;
  text-align: center;
  box-shadow: 0 10px 25px rgba(0,0,0,0.5);
}
h1 { font-size: 1.35rem; margin-top: 0; margin-bottom: 0.75rem; }
p { color: #94a3b8; font-size: 0.95rem; line-height: 1.5; margin: 0.5rem 0 1.5rem 0; }
code { background: #0f172a; padding: 2px 6px; border-radius: 4px; font-family: monospace; color: #cbd5e1; }
.btn {
  background: #2563eb;
  color: #ffffff;
  border: none;
  padding: 0.85rem 1.5rem;
  border-radius: 8px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.2s;
  width: 100%;
}
.btn:hover { background: #1d4ed8; }
.btn:disabled { opacity: 0.6; cursor: not-allowed; }
.status-msg { margin-top: 1rem; font-size: 0.875rem; color: #ef4444; }
.lock-notice { color: #64748b; font-size: 0.8rem; margin-top: 1.25rem; margin-bottom: 0; }
.success { color: #10b981; font-weight: 600; font-size: 1.1rem; }
.error { color: #ef4444; font-weight: 600; font-size: 1.1rem; }
.muted { color: #94a3b8; font-size: 0.875rem; }
"""

CONNECT_JS = """document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('connectBtn');
  const err = document.getElementById('errMsg');
  if (!btn) return;
  btn.addEventListener('click', async () => {
    btn.disabled = true;
    btn.innerText = 'Connecting to Meta...';
    if (err) err.hidden = true;
    try {
      const res = await fetch('/api/v1/instagram/auth/url', {credentials: 'include'});
      if (!res.ok) throw new Error('Authorization request failed (Status ' + res.status + ')');
      const data = await res.json();
      if (!data || !data.url) throw new Error('No authorization URL returned by server.');
      const parsed = new URL(data.url);
      if (parsed.protocol !== 'https:' || !['www.facebook.com', 'facebook.com'].includes(parsed.hostname)) {
        throw new Error('Untrusted authorization domain rejected: ' + parsed.hostname);
      }
      window.location.href = parsed.href;
    } catch (e) {
      if (err) {
        err.innerText = e.message;
        err.hidden = false;
      }
      btn.disabled = false;
      btn.innerText = 'Connect Instagram';
    }
  });
});
"""


@router.get("/connect/css", response_class=Response)
@router.get("/connect.css", response_class=Response)
def connect_css():
    """Serve the static stylesheet for Instagram OAuth pages."""
    return Response(
        content=CONNECT_CSS,
        media_type="text/css",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
    )


@router.get("/connect/js", response_class=Response)
@router.get("/connect.js", response_class=Response)
def connect_js():
    """Serve the external JavaScript for Instagram OAuth pages without inline scripts."""
    return Response(
        content=CONNECT_JS,
        media_type="application/javascript",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
    )


@router.get("/connect", response_class=HTMLResponse)
def connect_page(request: Request, _=Depends(require_admin_session)):
    """Render a standalone, authenticated button to initiate Instagram Meta OAuth."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Connect Instagram | OTTTracker</title>
  <link rel="stylesheet" href="/api/v1/instagram/connect/css">
  <script src="/api/v1/instagram/connect/js" defer></script>
</head>
<body>
  <div class="card">
    <h1>Connect Instagram</h1>
    <p>Authorize Meta OAuth for Facebook Page <code>1367686773098391</code> and Instagram <code>@otttracker.in</code>.</p>
    <button id="connectBtn" class="btn">Connect Instagram</button>
    <div id="errMsg" class="status-msg" hidden></div>
    <p class="lock-notice">&#128274; Publishing remains locked in read-only mode for this release.</p>
  </div>
</body>
</html>"""
    response = HTMLResponse(content=html, status_code=200)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@router.get("/auth/status")
def auth_status(
    db: Session = Depends(get_db),
    _=Depends(require_admin_session),
):
    """Check if Instagram OAuth is connected."""
    token = db.query(InstagramOAuthToken).filter_by(is_active=True).first()
    return {
        "connected": token is not None and token.expires_at is not None and token.expires_at.replace(tzinfo=timezone.utc) > datetime.now(timezone.utc),
        "publishing_readiness": "not_verified",
        "expires_at": token.expires_at.isoformat() if token and token.expires_at else None,
        "instagram_account_id": token.instagram_account_id if token else None,
        "facebook_page_id": token.facebook_page_id if token else None,
    }

@router.get("/auth/url")
def auth_url(request: Request, response: Response, admin_identity=Depends(require_admin_session)):
    if not settings.META_APP_ID or not settings.META_APP_SECRET:
        raise HTTPException(400, "Meta integration is not configured.")
    try:
        require_account_pins()
    except OAuthFailure:
        raise HTTPException(400, "Instagram account configuration needs review.") from None
    try:
        state, proof = create_state(request, admin_identity)
    except Exception:
        raise HTTPException(503, "Secure authorization is temporarily unavailable.") from None
    response.set_cookie(BINDING_COOKIE, proof, max_age=STATE_TTL_SECONDS, secure=True,
                        httponly=True, samesite="lax", path="/")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    params = {
        "client_id": settings.META_APP_ID,
        "redirect_uri": settings.META_REDIRECT_URI,
        "response_type": "code",
        "scope": ",".join(sorted(REQUIRED_SCOPES)),
        "state": state,
    }
    return {"url": f"https://www.facebook.com/{settings.META_GRAPH_API_VERSION}/dialog/oauth?{urlencode(params)}"}


def _oauth_response(stage: str | None = None, account_id: str | None = None) -> HTMLResponse:
    if stage is None:
        status_code = 200
        title = "Instagram Connected"
        heading = "Instagram Account Connected"
        body = (
            f"<p class='success'>&#10004; Account verified and connected successfully.</p>"
            f"<p><strong>Instagram Account ID:</strong> {account_id or 'Verified'}</p>"
            f"<p class='muted'>Publishing is held in read-only mode for this release.</p>"
        )
    else:
        status_code = 400
        title = "Connection Failed"
        heading = "Instagram Authorization Failed"
        safe_messages = {
            "state_validation": "Authorization state expired or was invalid. Please restart.",
            "access_denied": "Authorization was cancelled by user.",
            "missing_params": "Required authorization parameters were not received.",
            "token_exchange": "Token exchange with Meta could not be completed.",
            "configuration": "Instagram integration configuration needs review.",
            "token_expired": "The Meta token is invalid or expired.",
            "token_app_mismatch": "The Meta token belongs to an unexpected application.",
            "insufficient_permissions": "Required permissions were not granted.",
            "page_enumeration": "Unable to verify linked Facebook pages.",
            "account_mismatch": "The authorized account does not match the configured OTTTracker IDs.",
            "capability_check": "Account publishing capability checks could not complete.",
            "db_storage": "Failed to store authentication tokens in database.",
        }
        err_msg = safe_messages.get(stage, "Authorization could not be completed.")
        body = (
            f"<p class='error'>&#10008; {err_msg}</p>"
            f"<p class='muted'>Stage: <code>{stage}</code></p>"
        )

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | OTTTracker</title>
  <link rel="stylesheet" href="/api/v1/instagram/connect/css">
</head>
<body>
  <div class="card">
    <h1>{heading}</h1>
    {body}
  </div>
</body>
</html>"""

    response = HTMLResponse(content=html_content, status_code=status_code)
    response.delete_cookie(BINDING_COOKIE, secure=True, httponly=True, samesite="lax", path="/")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@router.get("/callback/", include_in_schema=False)
@router.get("/callback")
def auth_callback(request: Request, code: str | None = None, state: str | None = None,
                  error: str | None = None, db: Session = Depends(get_db)):
    stage = "state_validation"
    try:
        if not validate_state(state, request.cookies.get(BINDING_COOKIE), db):
            raise OAuthFailure("state_validation")
        require_account_pins()
        if error:
            raise OAuthFailure("access_denied")
        if not code or len(code) > 4096:
            raise OAuthFailure("missing_params")
        stage = "token_exchange"
        result = httpx.post(
            f"https://graph.facebook.com/{settings.META_GRAPH_API_VERSION}/oauth/access_token",
            data={"client_id": settings.META_APP_ID, "redirect_uri": settings.META_REDIRECT_URI,
                  "client_secret": settings.META_APP_SECRET, "code": code}, timeout=30,
        )
        result.raise_for_status()
        short_token = result.json().get("access_token")
        if not short_token:
            raise OAuthFailure(stage)
        long_result = InstagramClient(short_token).exchange_long_lived_token(settings.META_APP_ID, settings.META_APP_SECRET)
        token = long_result.get("access_token")
        if not token:
            raise OAuthFailure(stage)
        stage = "capability_check"
        account = verify_account(InstagramClient(token), token)
        stage = "db_storage"
        db.query(InstagramOAuthToken).filter_by(is_active=True).update({"is_active": False})
        db.add(InstagramOAuthToken(
            access_token=token, instagram_account_id=account.instagram_id,
            facebook_page_id=account.page_id,
            expires_at=datetime.fromtimestamp(account.expires_at, timezone.utc), is_active=True,
        ))
        db.commit()
        return _oauth_response(account_id=account.instagram_id)
    except Exception as exc:
        try:
            db.rollback()
        except Exception:
            pass  # Do not allow a cleanup exception to expose DB parameter values.
        stage = exc.stage if isinstance(exc, OAuthFailure) else stage
        # Never include exception text, Graph responses, tokens, codes or request URLs.
        logger.warning("Instagram OAuth failed: stage=%s", stage)
        return _oauth_response(stage=stage)

@router.get("/posts")
def list_posts(
    status: Optional[str] = Query(default=""),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=100),
    db: Session = Depends(get_db),
    _=Depends(require_admin_session),
):
    """List Instagram posts with filters."""
    query = db.query(InstagramPost).options(selectinload(InstagramPost.movie))

    if status:
        query = query.filter(InstagramPost.status == status)

    total = query.count()
    posts = (
        query
        .order_by(InstagramPost.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [
            {
                "id": p.id,
                "movie_id": p.movie_id,
                "movie_title": p.movie.title if p.movie else None,
                "platform": p.platform,
                "ott_release_date": p.ott_release_date.isoformat() if p.ott_release_date else None,
                "instagram_media_id": p.instagram_media_id,
                "permalink": p.permalink,
                "status": p.status,
                "error": p.error,
                "published_at": p.published_at.isoformat() if p.published_at else None,
            }
            for p in posts
        ],
    }


@router.post("/candidate/{movie_id}")
def prepare_candidate(
    movie_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_admin_session),
):
    """Admin-only candidate creation for an OTT release with idempotency."""
    movie = db.get(Movie, movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found.")
    ott_record = db.query(OttAvailability).filter_by(movie_id=movie_id).first()
    if not ott_record:
        raise HTTPException(status_code=404, detail="OTT record not found for this movie.")
    post = create_post_candidate(movie, ott_record, db)
    return {
        "post_id": post.id,
        "movie_id": post.movie_id,
        "movie_title": movie.title,
        "platform": post.platform,
        "status": post.status,
    }


@router.post("/posts/{post_id}/publish")
def manual_publish_post(
    post_id: int,
    image_url: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(require_admin_session),
):
    """Admin-only manual publishing endpoint with strict duplicate protection and publishing lock."""
    try:
        require_publishing_authorization(post_id)
    except InstagramPublishingDisabled as e:
        raise HTTPException(status_code=423, detail=str(e)) from None

    post = db.get(InstagramPost, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Instagram post candidate not found.")

    if post.status == "PUBLISHED" or post.instagram_media_id:
        raise HTTPException(status_code=409, detail="This post has already been published to Instagram.")

    duplicate = (
        db.query(InstagramPost)
        .filter(
            InstagramPost.movie_id == post.movie_id,
            InstagramPost.platform == post.platform,
            InstagramPost.status == "PUBLISHED",
            InstagramPost.id != post.id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=409,
            detail=f"Movie {post.movie_id} on {post.platform} was already published (Post #{duplicate.id}).",
        )

    resolved_image_url = image_url
    if not resolved_image_url:
        movie_title = post.movie.title if post.movie else ""
        slug = "".join(c if c.isalnum() else "_" for c in movie_title.lower()).strip("_")
        resolved_image_url = f"{settings.SITE_URL.rstrip('/')}/media/instagram/{post.movie_id}_{slug}_instagram.jpg"

    success = publish_instagram_post(post, resolved_image_url, db)
    if not success:
        raise HTTPException(status_code=502, detail=post.error or "Instagram publishing failed.")

    return {
        "success": True,
        "post_id": post.id,
        "movie_id": post.movie_id,
        "instagram_media_id": post.instagram_media_id,
        "permalink": post.permalink,
        "published_at": post.published_at.isoformat() if post.published_at else None,
    }

