from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, Dict
from starlette.middleware.base import BaseHTTPMiddleware
from jose import jwt, JWTError
from jose.backends.rsa_backend import RSAKey
import requests
from functools import lru_cache
from datetime import datetime

from app.services.auth_service import AuthService
from app.models.user import TokenPayload
from app.config import settings


security = HTTPBearer()
auth_service = AuthService()


@lru_cache(maxsize=1)
def get_cognito_public_keys() -> Dict[str, RSAKey]:
    """
    Fetch and cache Cognito public keys (JWKS) for JWT verification.
    Keys are cached to avoid repeated network calls.
    """
    if not settings.COGNITO_USER_POOL_ID or not settings.AWS_REGION:
        return {}
    
    jwks_url = f"https://cognito-idp.{settings.AWS_REGION}.amazonaws.com/{settings.COGNITO_USER_POOL_ID}/.well-known/jwks.json"
    
    try:
        response = requests.get(jwks_url, timeout=5)
        response.raise_for_status()
        jwks = response.json()
        
        # Convert JWKS to a dictionary of kid -> key
        keys = {}
        for key in jwks.get('keys', []):
            kid = key.get('kid')
            if kid:
                keys[kid] = key
        
        return keys
    except Exception as e:
        # If we can't fetch keys, log and return empty dict
        # This allows fallback to Phase 1 auth if Cognito is not configured
        print(f"Warning: Could not fetch Cognito public keys: {e}")
        return {}


def verify_cognito_token(token: str) -> TokenPayload:
    """
    Verify Cognito JWT token using public keys from JWKS endpoint.
    Validates signature, expiration, issuer, and audience.
    
    Requirements: 1.5, 18.1
    """
    # Get the token header to find the key ID
    try:
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get('kid')
        
        if not kid:
            raise ValueError("Token missing 'kid' in header")
        
        # Get public keys
        public_keys = get_cognito_public_keys()
        
        if not public_keys:
            raise ValueError("Cognito public keys not available")
        
        # Find the matching key
        if kid not in public_keys:
            raise ValueError("Token signed with unknown key")
        
        public_key = public_keys[kid]
        
        # Verify and decode the token
        # Cognito tokens should be verified against the user pool
        expected_issuer = f"https://cognito-idp.{settings.AWS_REGION}.amazonaws.com/{settings.COGNITO_USER_POOL_ID}"
        
        payload = jwt.decode(
            token,
            public_key,
            algorithms=['RS256'],
            audience=settings.COGNITO_CLIENT_ID,
            issuer=expected_issuer,
            options={
                'verify_signature': True,
                'verify_exp': True,
                'verify_aud': True,
                'verify_iss': True
            }
        )
        
        # Extract user information from Cognito token claims
        # Cognito tokens have 'sub' (user ID), 'email', 'username', etc.
        user_id = payload.get('sub')  # Cognito user ID (sub claim)
        email = payload.get('email')
        username = payload.get('cognito:username') or payload.get('username')
        exp = payload.get('exp')
        
        if not user_id:
            raise ValueError("Token missing 'sub' claim")
        
        return TokenPayload(
            user_id=user_id,
            email=email or username,  # Use email if available, otherwise username
            exp=exp
        )
        
    except JWTError as e:
        raise ValueError(f"Invalid Cognito token: {str(e)}")
    except Exception as e:
        raise ValueError(f"Token verification failed: {str(e)}")


async def verify_jwt_token(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> TokenPayload:
    """
    Extract and verify JWT token from Authorization header.
    Supports both Cognito JWT tokens (Phase 2) and custom JWT tokens (Phase 1).
    Validates token expiration and signature, extracts user information from token claims.
    Returns 401 error for invalid or expired tokens.
    
    Requirements: 1.5, 18.1, 18.3
    """
    token = credentials.credentials
    
    try:
        # Try Cognito token verification first if Cognito is configured
        if settings.COGNITO_USER_POOL_ID and settings.COGNITO_CLIENT_ID:
            try:
                payload = verify_cognito_token(token)
                
                # Attach user information to request state for use in route handlers
                request.state.user_id = payload.user_id
                request.state.email = payload.email
                
                return payload
            except ValueError as cognito_error:
                # If Cognito verification fails, try Phase 1 auth as fallback
                # This allows gradual migration from Phase 1 to Phase 2
                pass
        
        # Fallback to Phase 1 custom JWT verification
        payload = await auth_service.verify_token(token)
        
        # Attach user information to request state for use in route handlers
        request.state.user_id = payload.user_id
        request.state.email = payload.email
        
        return payload
        
    except ValueError as e:
        # Return 401 for invalid or expired tokens
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user_id(request: Request) -> str:
    """Get current user ID from request state"""
    if not hasattr(request.state, "user_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return request.state.user_id



async def verify_jwt_token_ws(token: str) -> Optional[str]:
    """
    Verify JWT token for WebSocket connections.
    Returns user_id if valid, None otherwise.
    """
    try:
        payload = await auth_service.verify_token(token)
        return payload.user_id
    except Exception:
        return None
