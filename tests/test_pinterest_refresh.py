import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock

from app.models.pinterest import PinterestOAuthToken
from app.services.pinterest.token_manager import get_valid_pinterest_token

def test_get_valid_pinterest_token_no_refresh_needed():
    db_mock = MagicMock()
    token = PinterestOAuthToken(
        access_token="valid_access_token",
        refresh_token="valid_refresh_token",
        expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        is_active=True
    )
    db_mock.query().filter_by().first.return_value = token
    
    access_token = get_valid_pinterest_token(db_mock)
    assert access_token == "valid_access_token"
    # Ensure no refresh was attempted
    db_mock.commit.assert_not_called()

@patch('app.services.pinterest.token_manager.PinterestClient')
def test_get_valid_pinterest_token_refresh_needed(mock_client_class):
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    mock_client.refresh_access_token.return_value = {
        "access_token": "new_access_token",
        "refresh_token": "new_refresh_token",
        "access_token_expiration": 3600,
        "refresh_token_expiration": 86400
    }
    
    db_mock = MagicMock()
    token = PinterestOAuthToken(
        access_token="old_access_token",
        refresh_token="old_refresh_token",
        expires_at=datetime.now(timezone.utc) - timedelta(minutes=10),
        is_active=True
    )
    db_mock.query().filter_by().first.return_value = token
    
    access_token = get_valid_pinterest_token(db_mock)
    
    mock_client_class.assert_called_once_with(access_token="old_access_token")
    mock_client.refresh_access_token.assert_called_once_with("old_refresh_token")
    
    assert access_token == "new_access_token"
    assert token.access_token == "new_access_token"
    assert token.refresh_token == "new_refresh_token"
    assert token.expires_at > datetime.now(timezone.utc)
    assert token.refresh_token_expires_at > datetime.now(timezone.utc)
    
    db_mock.commit.assert_called_once()
