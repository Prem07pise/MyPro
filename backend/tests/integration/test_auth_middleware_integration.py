"""
Integration tests for authentication middleware with API endpoints.
Tests that middleware properly protects endpoints and handles authentication.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.auth_service import AuthService


client = TestClient(app)
auth_service = AuthService()


@pytest.fixture(autouse=True)
def reset_auth_service():
    """Reset auth service state before each test"""
    auth_service._users.clear()
    auth_service._tokens_blacklist.clear()
    yield


@pytest.mark.asyncio
async def test_protected_endpoint_without_token():
    """Test that protected endpoint returns 401 without authentication token"""
    # Try to access protected endpoint without token
    response = client.get("/v1/projects")
    
    assert response.status_code == 403  # FastAPI HTTPBearer returns 403 when no credentials
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_protected_endpoint_with_valid_token():
    """Test that protected endpoint works with valid authentication token"""
    # First, create a user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert signup_response.status_code == 201
    token = signup_response.json()["token"]
    
    # Access protected endpoint with valid token
    response = client.get(
        "/v1/projects",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert "projects" in response.json()


@pytest.mark.asyncio
async def test_protected_endpoint_with_invalid_token():
    """Test that protected endpoint returns 401 with invalid token"""
    # Try to access protected endpoint with invalid token
    response = client.get(
        "/v1/projects",
        headers={"Authorization": "Bearer invalid_token_123"}
    )
    
    assert response.status_code == 401
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_protected_endpoint_with_expired_token():
    """Test that protected endpoint returns 401 with expired token"""
    # Create a user
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert signup_response.status_code == 201
    
    # Create an expired token manually
    from datetime import datetime, timedelta
    from jose import jwt
    
    user_id = signup_response.json()["user_id"]
    expired_time = datetime.utcnow() - timedelta(hours=1)  # 1 hour ago
    
    payload = {
        "user_id": user_id,
        "email": "test@example.com",
        "exp": int(expired_time.timestamp()),
        "iat": int((expired_time - timedelta(hours=1)).timestamp())
    }
    
    expired_token = jwt.encode(
        payload,
        auth_service.jwt_secret,
        algorithm=auth_service.jwt_algorithm
    )
    
    # Try to access protected endpoint with expired token
    response = client.get(
        "/v1/projects",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    
    assert response.status_code == 401
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_protected_endpoint_with_blacklisted_token():
    """Test that protected endpoint returns 401 with logged out (blacklisted) token"""
    # Create a user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert signup_response.status_code == 201
    token = signup_response.json()["token"]
    
    # Verify token works initially
    response = client.get(
        "/v1/projects",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    
    # Logout (blacklist the token)
    logout_response = client.post(
        "/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert logout_response.status_code == 200
    
    # Try to access protected endpoint with blacklisted token
    response = client.get(
        "/v1/projects",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 401
    assert "invalidated" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_middleware_attaches_user_info_to_request():
    """Test that middleware attaches user information to request state"""
    # Create a user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert signup_response.status_code == 201
    token = signup_response.json()["token"]
    user_id = signup_response.json()["user_id"]
    
    # Create a project (which uses request.state.user_id internally)
    create_response = client.post(
        "/v1/projects",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Project",
            "description": "Testing middleware"
        }
    )
    
    assert create_response.status_code == 201
    project = create_response.json()
    
    # Verify the project was created with the correct owner_id
    assert project["owner_id"] == user_id


@pytest.mark.asyncio
async def test_verify_endpoint_with_valid_token():
    """Test that /verify endpoint works with valid token"""
    # Create a user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert signup_response.status_code == 201
    token = signup_response.json()["token"]
    user_id = signup_response.json()["user_id"]
    
    # Verify token
    verify_response = client.get(
        "/v1/auth/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert verify_response.status_code == 200
    data = verify_response.json()
    assert data["user_id"] == user_id
    assert data["email"] == "test@example.com"
    assert data["is_valid"] is True
