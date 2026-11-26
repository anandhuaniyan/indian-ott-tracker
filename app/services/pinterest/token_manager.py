from datetime import datetime, timezone, timedelta
import logging
from sqlalchemy.orm import Session
from app.models.pinterest import PinterestOAuthToken
from app.services.pinterest.client import PinterestClient, PinterestAPIError

logger = logging.getLogger(__name__)

def get_valid_pinterest_token(db: Session) -> str:
    """Get a valid Pinterest access token, refreshing if necessary."""
    token = db.query(PinterestOAuthToken).filter_by(is_active=True).first()
    if not token:
        raise Exception("No active Pinterest OAuth token found.")

    # Check if access token is expired or expiring in the next 5 minutes
    now = datetime.now(timezone.utc)
    if token.expires_at and token.expires_at < (now + timedelta(minutes=5)):
        logger.info("Pinterest access token expired/expiring. Refreshing...")
        if not token.refresh_token:
            raise Exception("Cannot refresh Pinterest token: no refresh_token stored.")

        client = PinterestClient(access_token=token.access_token)
        try:
            token_data = client.refresh_access_token(token.refresh_token)
        except PinterestAPIError as e:
            logger.error(f"Failed to refresh Pinterest token: {e}")
            raise Exception(f"Failed to refresh Pinterest token: {e}")

        token.access_token = token_data["access_token"]
        
        expires_in = token_data.get("access_token_expiration", token_data.get("expires_in", 0))
        if expires_in:
            token.expires_at = now + timedelta(seconds=expires_in)
            
        if "refresh_token" in token_data:
            token.refresh_token = token_data["refresh_token"]
            refresh_expires_in = token_data.get("refresh_token_expiration", token_data.get("refresh_token_expires_in", 0))
            if refresh_expires_in:
                token.refresh_token_expires_at = now + timedelta(seconds=refresh_expires_in)
                
        db.commit()

    return token.access_token
