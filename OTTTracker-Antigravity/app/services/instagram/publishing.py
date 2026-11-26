"""Instagram publishing workflows and logic."""

import logging
from datetime import datetime, timezone
import time
from sqlalchemy.orm import Session
from urllib.parse import urljoin

from app.config.settings import settings
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.instagram.client import InstagramClient, InstagramAPIError

logger = logging.getLogger(__name__)


def get_active_token(db: Session) -> InstagramOAuthToken | None:
    """Get the active Instagram OAuth token."""
    return db.query(InstagramOAuthToken).filter_by(is_active=True).first()


def format_caption(movie: Movie, ott_record: OttAvailability) -> str:
    """Format the Instagram post caption for a movie release."""
    date_str = ott_record.ott_release_date.strftime("%B %d, %Y") if ott_record.ott_release_date else "Coming Soon"
    platform = ott_record.provider if ott_record.provider else "OTT"
    
    caption = f"🎬 {movie.title} is now available on {platform}!\n\n"
    if movie.tagline:
        caption += f"\"{movie.tagline}\"\n\n"
        
    caption += f"📅 Release Date: {date_str}\n"
    if movie.runtime:
        caption += f"⏱️ Runtime: {movie.runtime} mins\n"
    
    genres = [g.name for g in movie.genres]
    if genres:
        caption += f"🎭 Genres: {', '.join(genres)}\n"
        
    caption += f"\nFind out more at otttracker.in/movie/{movie.id}\n"
    
    # Add hashtags
    tags = ["OTTTracker", movie.title.replace(" ", ""), platform.replace(" ", "")]
    if genres:
        tags.extend([g.replace(" ", "") for g in genres[:3]])
    
    caption += "\n" + " ".join(f"#{t}" for t in tags)
    return caption


def create_post_candidate(movie: Movie, ott_record: OttAvailability, db: Session) -> InstagramPost | None:
    """Create a new Instagram post candidate for an OTT release. Idempotent."""
    existing = db.query(InstagramPost).filter_by(
        movie_id=movie.id,
        platform=ott_record.provider if ott_record.provider else "Unknown",
        ott_release_date=ott_record.ott_release_date
    ).first()
    
    if existing:
        return existing
        
    post = InstagramPost(
        movie_id=movie.id,
        platform=ott_record.provider if ott_record.provider else "Unknown",
        ott_release_date=ott_record.ott_release_date,
        status="READY_FOR_REVIEW"
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def publish_instagram_post(post: InstagramPost, image_url: str, db: Session) -> bool:
    """Publish a post candidate to Instagram."""
    token = get_active_token(db)
    if not token or not token.instagram_account_id:
        post.status = "FAILED"
        post.error = "No active Instagram connection or account ID found."
        db.commit()
        return False

    client = InstagramClient(token.access_token)
    
    movie = post.movie
    ott_record = db.query(OttAvailability).filter_by(movie_id=movie.id, ott_release_date=post.ott_release_date).first()
    if not ott_record:
        post.status = "FAILED"
        post.error = "OTT record not found for formatting caption."
        db.commit()
        return False
        
    caption = format_caption(movie, ott_record)
    
    try:
        # Step 1: Create media container
        if not post.instagram_container_id:
            container_res = client.create_media_container(
                instagram_account_id=token.instagram_account_id,
                image_url=image_url,
                caption=caption
            )
            post.instagram_container_id = container_res.get("id")
            db.commit()
            
        # Step 2: Poll container status
        container_id = post.instagram_container_id
        max_attempts = 5
        ready = False
        
        for i in range(max_attempts):
            status_res = client.check_container_status(container_id)
            status_code = status_res.get("status_code")
            if status_code == "FINISHED":
                ready = True
                break
            elif status_code == "ERROR":
                post.status = "FAILED"
                post.error = f"Media processing failed: {status_res.get('status')}"
                db.commit()
                return False
                
            time.sleep(2)
            
        if not ready:
            post.status = "FAILED"
            post.error = "Media processing timed out."
            db.commit()
            return False
            
        # Step 3: Publish media
        publish_res = client.publish_media(
            instagram_account_id=token.instagram_account_id,
            creation_id=container_id
        )
        post.instagram_media_id = publish_res.get("id")
        
        # Step 4: Get permalink
        details = client.get_media_details(post.instagram_media_id)
        post.permalink = details.get("permalink")
        
        post.status = "PUBLISHED"
        post.published_at = datetime.now(timezone.utc)
        post.error = None
        db.commit()
        return True
        
    except InstagramAPIError as e:
        post.status = "FAILED"
        post.error = f"API Error: {str(e)}"
        db.commit()
        return False
    except Exception as e:
        post.status = "FAILED"
        post.error = f"Internal Error: {str(e)}"
        db.commit()
        return False
