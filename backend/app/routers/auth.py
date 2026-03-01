from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials

from app.models.user import UserCreate, UserLogin, AuthResponse
from app.services.auth_service import AuthService
from app.middleware.auth_middleware import security, verify_jwt_token


router = APIRouter(prefix="/v1/auth", tags=["authentication"])
auth_service = AuthService()


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserCreate):
    """Register a new user"""
    try:
        response = await auth_service.signup(user_data)
        return response
    except ValueError as e:
        if "already exists" in str(e):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=AuthResponse)
async def login(credentials: UserLogin):
    """Authenticate a user"""
    try:
        response = await auth_service.login(credentials)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Logout a user"""
    token = credentials.credentials
    await auth_service.logout(token)
    return {"message": "Logged out successfully"}


@router.get("/verify")
async def verify(token_payload = Depends(verify_jwt_token)):
    """Verify a JWT token"""
    return {
        "user_id": token_payload.user_id,
        "email": token_payload.email,
        "is_valid": True
    }
