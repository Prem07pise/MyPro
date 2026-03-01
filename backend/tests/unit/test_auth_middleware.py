"""
Unit tests for authentication middleware.
Tests JWT token extraction, validation, and request state attachment.
"""
import pytest
from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials
from unittest.mock import Mock, AsyncMock, patch

from app.middleware.auth_middleware import verify_jwt_token, get_current_user_id
from app.models.user import TokenPayload


@pytest.mark.asyncio
async def test_verify_jwt_token_valid():
    """Test that valid JWT token is verified and user info attached to request"""
    # Create mock request
    request = Mock(spec=Request)
    request.state = Mock()
    
    # Create mock credentials
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="valid_token_123"
    )
    
    # Mock the auth service verify_token method
    expected_payload = TokenPayload(
        user_id="user-123",
        email="test@example.com",
        exp=1234567890
    )
    
    with patch('app.middleware.auth_middleware.auth_service.verify_token', new_callable=AsyncMock) as mock_verify:
        mock_verify.return_value = expected_payload
        
        # Call the middleware function
        result = await verify_jwt_token(request, credentials)
        
        # Verify token was validated
        mock_verify.assert_called_once_with("valid_token_123")
        
        # Verify user info was attached to request state
        assert request.state.user_id == "user-123"
        assert request.state.email == "test@example.com"
        
        # Verify payload was returned
        assert result.user_id == "user-123"
        assert result.email == "test@example.com"


@pytest.mark.asyncio
async def test_verify_jwt_token_invalid():
    """Test that invalid JWT token returns 401 error"""
    # Create mock request
    request = Mock(spec=Request)
    request.state = Mock()
    
    # Create mock credentials
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid_token"
    )
    
    # Mock the auth service to raise ValueError for invalid token
    with patch('app.middleware.auth_middleware.auth_service.verify_token', new_callable=AsyncMock) as mock_verify:
        mock_verify.side_effect = ValueError("Invalid token")
        
        # Verify that HTTPException with 401 is raised
        with pytest.raises(HTTPException) as exc_info:
            await verify_jwt_token(request, credentials)
        
        assert exc_info.value.status_code == 401
        assert "Invalid token" in str(exc_info.value.detail)
        assert exc_info.value.headers == {"WWW-Authenticate": "Bearer"}


@pytest.mark.asyncio
async def test_verify_jwt_token_expired():
    """Test that expired JWT token returns 401 error"""
    # Create mock request
    request = Mock(spec=Request)
    request.state = Mock()
    
    # Create mock credentials
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="expired_token"
    )
    
    # Mock the auth service to raise ValueError for expired token
    with patch('app.middleware.auth_middleware.auth_service.verify_token', new_callable=AsyncMock) as mock_verify:
        mock_verify.side_effect = ValueError("Token has expired")
        
        # Verify that HTTPException with 401 is raised
        with pytest.raises(HTTPException) as exc_info:
            await verify_jwt_token(request, credentials)
        
        assert exc_info.value.status_code == 401
        assert "Token has expired" in str(exc_info.value.detail)


@pytest.mark.asyncio
async def test_verify_jwt_token_blacklisted():
    """Test that blacklisted (logged out) token returns 401 error"""
    # Create mock request
    request = Mock(spec=Request)
    request.state = Mock()
    
    # Create mock credentials
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="blacklisted_token"
    )
    
    # Mock the auth service to raise ValueError for blacklisted token
    with patch('app.middleware.auth_middleware.auth_service.verify_token', new_callable=AsyncMock) as mock_verify:
        mock_verify.side_effect = ValueError("Token has been invalidated")
        
        # Verify that HTTPException with 401 is raised
        with pytest.raises(HTTPException) as exc_info:
            await verify_jwt_token(request, credentials)
        
        assert exc_info.value.status_code == 401
        assert "Token has been invalidated" in str(exc_info.value.detail)


def test_get_current_user_id_success():
    """Test getting user ID from request state"""
    # Create mock request with user_id in state
    request = Mock(spec=Request)
    request.state = Mock()
    request.state.user_id = "user-123"
    
    # Get user ID
    user_id = get_current_user_id(request)
    
    assert user_id == "user-123"


def test_get_current_user_id_not_authenticated():
    """Test that missing user_id in request state raises 401 error"""
    # Create mock request without user_id in state
    request = Mock(spec=Request)
    request.state = Mock(spec=[])  # Empty state
    
    # Verify that HTTPException with 401 is raised
    with pytest.raises(HTTPException) as exc_info:
        get_current_user_id(request)
    
    assert exc_info.value.status_code == 401
    assert "Not authenticated" in str(exc_info.value.detail)
