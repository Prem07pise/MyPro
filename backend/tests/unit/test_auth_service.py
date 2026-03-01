"""
Unit tests for AuthService (Phase 1 - JWT with in-memory storage)
"""
import pytest
from datetime import datetime, timedelta
from jose import jwt

from app.services.auth_service import AuthService
from app.models.user import UserCreate, UserLogin
from app.config import settings


@pytest.fixture
def auth_service():
    """Create a fresh AuthService instance for each test"""
    # Clear class-level storage before each test
    AuthService._users.clear()
    AuthService._tokens_blacklist.clear()
    return AuthService()


@pytest.mark.asyncio
async def test_signup_with_valid_credentials(auth_service):
    """Test signup with valid email and password"""
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    
    response = await auth_service.signup(user_data)
    
    assert response.email == "test@example.com"
    assert response.user_id is not None
    assert response.token is not None
    assert response.expires_at is not None
    
    # Verify token can be decoded
    payload = jwt.decode(
        response.token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    assert payload["email"] == "test@example.com"
    assert payload["user_id"] == response.user_id


@pytest.mark.asyncio
async def test_signup_with_invalid_email(auth_service):
    """Test signup with invalid email format"""
    # Pydantic's EmailStr will catch this before our validator
    with pytest.raises(Exception):  # Can be ValidationError or ValueError
        user_data = UserCreate(
            email="invalid-email",
            password="TestPass123"
        )
        await auth_service.signup(user_data)


@pytest.mark.asyncio
async def test_signup_with_weak_password(auth_service):
    """Test signup with weak password"""
    user_data = UserCreate(
        email="test@example.com",
        password="weak"
    )
    
    with pytest.raises(ValueError, match="Password must be at least 8 characters"):
        await auth_service.signup(user_data)


@pytest.mark.asyncio
async def test_signup_with_duplicate_email(auth_service):
    """Test signup with already existing email"""
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    
    # First signup should succeed
    await auth_service.signup(user_data)
    
    # Second signup with same email should fail
    with pytest.raises(ValueError, match="Email already exists"):
        await auth_service.signup(user_data)


@pytest.mark.asyncio
async def test_login_with_valid_credentials(auth_service):
    """Test login with correct credentials"""
    # First create a user
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    signup_response = await auth_service.signup(user_data)
    
    # Now login
    login_data = UserLogin(
        email="test@example.com",
        password="TestPass123"
    )
    login_response = await auth_service.login(login_data)
    
    assert login_response.email == "test@example.com"
    assert login_response.user_id == signup_response.user_id
    assert login_response.token is not None


@pytest.mark.asyncio
async def test_login_with_invalid_email(auth_service):
    """Test login with non-existent email"""
    login_data = UserLogin(
        email="nonexistent@example.com",
        password="TestPass123"
    )
    
    with pytest.raises(ValueError, match="Invalid credentials"):
        await auth_service.login(login_data)


@pytest.mark.asyncio
async def test_login_with_wrong_password(auth_service):
    """Test login with incorrect password"""
    # First create a user
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    await auth_service.signup(user_data)
    
    # Try to login with wrong password
    login_data = UserLogin(
        email="test@example.com",
        password="WrongPass123"
    )
    
    with pytest.raises(ValueError, match="Invalid credentials"):
        await auth_service.login(login_data)


@pytest.mark.asyncio
async def test_verify_token_valid(auth_service):
    """Test token verification with valid token"""
    # Create user and get token
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    response = await auth_service.signup(user_data)
    
    # Verify token
    token_payload = await auth_service.verify_token(response.token)
    
    assert token_payload.email == "test@example.com"
    assert token_payload.user_id == response.user_id
    assert token_payload.exp is not None


@pytest.mark.asyncio
async def test_verify_token_invalid(auth_service):
    """Test token verification with invalid token"""
    with pytest.raises(ValueError, match="Invalid token"):
        await auth_service.verify_token("invalid.token.here")


@pytest.mark.asyncio
async def test_logout_invalidates_token(auth_service):
    """Test that logout adds token to blacklist"""
    # Create user and get token
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    response = await auth_service.signup(user_data)
    
    # Verify token works before logout
    token_payload = await auth_service.verify_token(response.token)
    assert token_payload.email == "test@example.com"
    
    # Logout
    result = await auth_service.logout(response.token)
    assert result is True
    
    # Verify token is now invalid
    with pytest.raises(ValueError, match="Token has been invalidated"):
        await auth_service.verify_token(response.token)


@pytest.mark.asyncio
async def test_jwt_token_contains_user_id_and_expiration(auth_service):
    """Test that JWT token contains user ID and expiration time"""
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123"
    )
    response = await auth_service.signup(user_data)
    
    # Decode token
    payload = jwt.decode(
        response.token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    
    # Check required fields
    assert "user_id" in payload
    assert "email" in payload
    assert "exp" in payload
    assert "iat" in payload
    
    # Verify expiration is in the future
    exp_timestamp = payload["exp"]
    assert exp_timestamp > datetime.utcnow().timestamp()
