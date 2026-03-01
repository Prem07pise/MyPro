"""
Unit tests for Cognito JWT token verification in authentication middleware.
Tests Cognito token validation, signature verification, and claim extraction.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from jose import jwt

from app.middleware.auth_middleware import verify_cognito_token, get_cognito_public_keys
from app.models.user import TokenPayload


@pytest.fixture
def mock_cognito_keys():
    """Mock Cognito public keys (JWKS)"""
    return {
        "test-kid-123": {
            "kid": "test-kid-123",
            "alg": "RS256",
            "kty": "RSA",
            "use": "sig",
            "n": "test-modulus",
            "e": "AQAB"
        }
    }


@pytest.fixture
def mock_settings():
    """Mock settings with Cognito configuration"""
    with patch('app.middleware.auth_middleware.settings') as mock:
        mock.COGNITO_USER_POOL_ID = "us-east-1_TestPool"
        mock.COGNITO_CLIENT_ID = "test-client-id"
        mock.AWS_REGION = "us-east-1"
        yield mock


def test_get_cognito_public_keys_success(mock_settings):
    """Test successful fetching of Cognito public keys"""
    # Clear the cache first
    get_cognito_public_keys.cache_clear()
    
    mock_jwks = {
        "keys": [
            {
                "kid": "key1",
                "alg": "RS256",
                "kty": "RSA",
                "use": "sig"
            },
            {
                "kid": "key2",
                "alg": "RS256",
                "kty": "RSA",
                "use": "sig"
            }
        ]
    }
    
    with patch('app.middleware.auth_middleware.requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = mock_jwks
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        keys = get_cognito_public_keys()
        
        assert "key1" in keys
        assert "key2" in keys
        assert keys["key1"]["kid"] == "key1"
        assert keys["key2"]["kid"] == "key2"


def test_get_cognito_public_keys_no_config():
    """Test that empty dict is returned when Cognito is not configured"""
    # Clear the cache first
    get_cognito_public_keys.cache_clear()
    
    with patch('app.middleware.auth_middleware.settings') as mock_settings:
        mock_settings.COGNITO_USER_POOL_ID = None
        mock_settings.AWS_REGION = None
        
        keys = get_cognito_public_keys()
        
        assert keys == {}


def test_get_cognito_public_keys_network_error(mock_settings):
    """Test that empty dict is returned on network error"""
    # Clear the cache first
    get_cognito_public_keys.cache_clear()
    
    with patch('app.middleware.auth_middleware.requests.get') as mock_get:
        mock_get.side_effect = Exception("Network error")
        
        keys = get_cognito_public_keys()
        
        assert keys == {}


def test_verify_cognito_token_success(mock_settings, mock_cognito_keys):
    """Test successful Cognito token verification"""
    # Mock token payload
    token_payload = {
        "sub": "cognito-user-123",
        "email": "test@example.com",
        "cognito:username": "testuser",
        "exp": 9999999999,  # Far future
        "iss": f"https://cognito-idp.us-east-1.amazonaws.com/us-east-1_TestPool",
        "aud": "test-client-id"
    }
    
    # Create a mock token
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys, \
         patch('app.middleware.auth_middleware.jwt.decode') as mock_decode:
        
        mock_header.return_value = {"kid": "test-kid-123"}
        mock_keys.return_value = mock_cognito_keys
        mock_decode.return_value = token_payload
        
        result = verify_cognito_token(mock_token)
        
        assert isinstance(result, TokenPayload)
        assert result.user_id == "cognito-user-123"
        assert result.email == "test@example.com"
        assert result.exp == 9999999999


def test_verify_cognito_token_missing_kid(mock_settings):
    """Test that token without kid in header is rejected"""
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header:
        mock_header.return_value = {}  # No kid
        
        with pytest.raises(ValueError) as exc_info:
            verify_cognito_token(mock_token)
        
        assert "missing 'kid'" in str(exc_info.value).lower()


def test_verify_cognito_token_no_public_keys(mock_settings):
    """Test that token is rejected when public keys are not available"""
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys:
        
        mock_header.return_value = {"kid": "test-kid-123"}
        mock_keys.return_value = {}  # No keys available
        
        with pytest.raises(ValueError) as exc_info:
            verify_cognito_token(mock_token)
        
        assert "public keys not available" in str(exc_info.value).lower()


def test_verify_cognito_token_unknown_key(mock_settings, mock_cognito_keys):
    """Test that token signed with unknown key is rejected"""
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys:
        
        mock_header.return_value = {"kid": "unknown-kid"}
        mock_keys.return_value = mock_cognito_keys
        
        with pytest.raises(ValueError) as exc_info:
            verify_cognito_token(mock_token)
        
        assert "unknown key" in str(exc_info.value).lower()


def test_verify_cognito_token_missing_sub(mock_settings, mock_cognito_keys):
    """Test that token without sub claim is rejected"""
    token_payload = {
        "email": "test@example.com",
        "exp": 9999999999,
        "iss": f"https://cognito-idp.us-east-1.amazonaws.com/us-east-1_TestPool",
        "aud": "test-client-id"
    }
    
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys, \
         patch('app.middleware.auth_middleware.jwt.decode') as mock_decode:
        
        mock_header.return_value = {"kid": "test-kid-123"}
        mock_keys.return_value = mock_cognito_keys
        mock_decode.return_value = token_payload
        
        with pytest.raises(ValueError) as exc_info:
            verify_cognito_token(mock_token)
        
        assert "missing 'sub'" in str(exc_info.value).lower()


def test_verify_cognito_token_uses_username_fallback(mock_settings, mock_cognito_keys):
    """Test that username is used as fallback when email is not present"""
    token_payload = {
        "sub": "cognito-user-123",
        "cognito:username": "testuser",
        "exp": 9999999999,
        "iss": f"https://cognito-idp.us-east-1.amazonaws.com/us-east-1_TestPool",
        "aud": "test-client-id"
    }
    
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys, \
         patch('app.middleware.auth_middleware.jwt.decode') as mock_decode:
        
        mock_header.return_value = {"kid": "test-kid-123"}
        mock_keys.return_value = mock_cognito_keys
        mock_decode.return_value = token_payload
        
        result = verify_cognito_token(mock_token)
        
        assert result.email == "testuser"  # Username used as fallback


def test_verify_cognito_token_jwt_error(mock_settings, mock_cognito_keys):
    """Test that JWTError is caught and converted to ValueError"""
    from jose import JWTError
    
    mock_token = "mock.jwt.token"
    
    with patch('app.middleware.auth_middleware.jwt.get_unverified_header') as mock_header, \
         patch('app.middleware.auth_middleware.get_cognito_public_keys') as mock_keys, \
         patch('app.middleware.auth_middleware.jwt.decode') as mock_decode:
        
        mock_header.return_value = {"kid": "test-kid-123"}
        mock_keys.return_value = mock_cognito_keys
        mock_decode.side_effect = JWTError("Invalid signature")
        
        with pytest.raises(ValueError) as exc_info:
            verify_cognito_token(mock_token)
        
        assert "invalid cognito token" in str(exc_info.value).lower()
