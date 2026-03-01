"""
Integration tests for authentication endpoints
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_signup_endpoint():
    """Test signup endpoint with valid data"""
    response = client.post(
        "/v1/auth/signup",
        json={
            "email": "integration@example.com",
            "password": "TestPass123"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "integration@example.com"
    assert "user_id" in data
    assert "token" in data
    assert "expires_at" in data


def test_signup_duplicate_email():
    """Test signup with duplicate email"""
    # First signup
    client.post(
        "/v1/auth/signup",
        json={
            "email": "duplicate@example.com",
            "password": "TestPass123"
        }
    )
    
    # Second signup with same email
    response = client.post(
        "/v1/auth/signup",
        json={
            "email": "duplicate@example.com",
            "password": "TestPass123"
        }
    )
    
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_login_endpoint():
    """Test login endpoint with valid credentials"""
    # First create a user
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "login@example.com",
            "password": "TestPass123"
        }
    )
    assert signup_response.status_code == 201
    
    # Now login
    login_response = client.post(
        "/v1/auth/login",
        json={
            "email": "login@example.com",
            "password": "TestPass123"
        }
    )
    
    assert login_response.status_code == 200
    data = login_response.json()
    assert data["email"] == "login@example.com"
    assert "token" in data


def test_login_invalid_credentials():
    """Test login with invalid credentials"""
    response = client.post(
        "/v1/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "WrongPass123"
        }
    )
    
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_verify_endpoint():
    """Test token verification endpoint"""
    # Create user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "verify@example.com",
            "password": "TestPass123"
        }
    )
    token = signup_response.json()["token"]
    
    # Verify token
    verify_response = client.get(
        "/v1/auth/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert verify_response.status_code == 200
    data = verify_response.json()
    assert data["email"] == "verify@example.com"
    assert data["is_valid"] is True


def test_logout_endpoint():
    """Test logout endpoint"""
    # Create user and get token
    signup_response = client.post(
        "/v1/auth/signup",
        json={
            "email": "logout@example.com",
            "password": "TestPass123"
        }
    )
    token = signup_response.json()["token"]
    
    # Logout
    logout_response = client.post(
        "/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert logout_response.status_code == 200
    assert "Logged out successfully" in logout_response.json()["message"]
    
    # Try to verify token after logout (should fail)
    verify_response = client.get(
        "/v1/auth/verify",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert verify_response.status_code == 401


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/v1/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
