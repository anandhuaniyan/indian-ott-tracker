"""Instagram Admin API."""

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, selectinload
from typing import Optional
from urllib.parse import urlencode
import httpx
from datetime import datetime, timezone, timedelta

from app.core.session_auth import require_admin_session, require_same_origin
from app.database.connection import get_db
from app.config.settings import settings
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.services.instagram.client import InstagramClient
from app.services.instagram.publishing import publish_instagram_post

router = APIRouter(
    prefix="/api/v1/instagram",
    tags=["Instagram"],
    dependencies=[Depends(require_same_origin)],
)


@router.get("/auth/status")
def auth_status(
    db: Session = Depends(get_db),
    _=Depends(require_admin_session),
):
    """Check if Instagram OAuth is connected."""
    token = db.query(InstagramOAuthToken).filter_by(is_active=True).first()
    return {
        "connected": token is not None,
        "expires_at": token.expires_at.isoformat() if token and token.expires_at else None,
        "instagram_account_id": token.instagram_account_id if token else None,
        "facebook_page_id": token.facebook_page_id if token else None,
    }

@router.get("/auth/url")
def auth_url(_=Depends(require_admin_session)):
    """Get Meta OAuth URL."""
    if not settings.META_APP_ID:
        raise HTTPException(400, "Meta integration is not configured.")
    
    params = {
        "client_id": settings.META_APP_ID,
        "redirect_uri": settings.META_REDIRECT_URI,
        "response_type": "code",
        "scope": "pages_show_list,pages_read_engagement,instagram_basic,instagram_content_publish",
        "state": "admin-insta-auth"
    }
    return {"url": f"https://www.facebook.com/{settings.META_GRAPH_API_VERSION}/dialog/oauth?{urlencode(params)}"}

@router.get("/callback")
def auth_callback(
    code: str,
    state: str,
    error: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Handle Meta OAuth callback."""
    if error:
        return RedirectResponse("/admin/instagram?oauth=failed")

    try:
        token_res = httpx.get(
            f"https://graph.facebook.com/{settings.META_GRAPH_API_VERSION}/oauth/access_token",
            params={
                "client_id": settings.META_APP_ID,
                "redirect_uri": settings.META_REDIRECT_URI,
                "client_secret": settings.META_APP_SECRET,
                "code": code
            }
        ).json()
        
        short_token = token_res.get("access_token")
        if not short_token:
            raise Exception("No access token returned")

        client = InstagramClient(short_token)
        long_token_res = client.exchange_long_lived_token(settings.META_APP_ID, settings.META_APP_SECRET)
        long_token = long_token_res.get("access_token", short_token)
        
        client = InstagramClient(long_token)
        accounts_res = client.get_user_accounts()
        pages = accounts_res.get("data", [])
        
        ig_account_id = None
        fb_page_id = None
        for page in pages:
            if "instagram_business_account" in page:
                ig_account_id = page["instagram_business_account"].get("id")
                fb_page_id = page.get("id")
                break
                
        if not ig_account_id:
            raise Exception("No linked Instagram Business account found")
            
        db.query(InstagramOAuthToken).update({"is_active": False})
        
        new_token = InstagramOAuthToken(
            access_token=long_token,
            instagram_account_id=ig_account_id,
            facebook_page_id=fb_page_id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=60),
            is_active=True
        )
        db.add(new_token)
        db.commit()
        
        return RedirectResponse("/admin/instagram?oauth=connected")
    except Exception as e:
        import logging
        logging.error(f"Meta OAuth Error: {e}")
        return RedirectResponse("/admin/instagram?oauth=failed")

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
