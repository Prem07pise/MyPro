from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Dict, Optional
import uuid
import bcrypt

from app.config import settings
from app.models.user import UserCreate, UserLogin, AuthResponse, TokenPayload, User
from app.utils.validators import validate_email, validate_password


class AuthService:
    """
    Phase 1 Authentication Service with JWT token generation and in-memory storage.
    This will be replaced with Cognito integration in Phase 2.
    """
    
    # Class-level storage shared across all instances (for Phase 1 only)
    _users: Dict[str, Dict] = {}  # email -> user data
    _tokens_blacklist: set = set()  # blacklisted tokens
    
    def __init__(self):
        # JWT configuration
        self.jwt_secret = settings.JWT_SECRET_KEY
        self.jwt_algorithm = settings.JWT_ALGORITHM
        self.jwt_expiration_minutes = settings.JWT_EXPIRATION_MINUTES
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    
    def _generate_jwt_token(self, user_id: str, email: str) -> tuple[str, datetime]:
        """Generate JWT token with user ID and expiration time"""
        expires_at = datetime.utcnow() + timedelta(minutes=self.jwt_expiration_minutes)
        
        payload = {
            "user_id": user_id,
            "email": email,
            "exp": int(expires_at.timestamp()),
            "iat": int(datetime.utcnow().timestamp())
        }
        
        token = jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
        return token, expires_at
    
    async def signup(self, user_data: UserCreate) -> AuthResponse:
        """
        Register a new user with email and password validation.
        Stores user in memory and returns JWT token.
        """
        # Validate email format
        if not validate_email(user_data.email):
            raise ValueError("Invalid email format")
        
        # Validate password strength
        is_valid, error_msg = validate_password(user_data.password)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Check if email already exists
        if user_data.email in self._users:
            raise ValueError("Email already exists")
        
        # Generate user ID
        user_id = str(uuid.uuid4())
        
        # Hash password
        hashed_password = self._hash_password(user_data.password)
        
        # Store user in memory
        self._users[user_data.email] = {
            "user_id": user_id,
            "email": user_data.email,
            "hashed_password": hashed_password,
            "created_at": datetime.utcnow()
        }
        
        # Generate JWT token
        token, expires_at = self._generate_jwt_token(user_id, user_data.email)
        
        return AuthResponse(
            user_id=user_id,
            email=user_data.email,
            token=token,
            expires_at=expires_at.isoformat()
        )
    
    async def login(self, credentials: UserLogin) -> AuthResponse:
        """
        Authenticate user with credential verification.
        Returns JWT token on successful authentication.
        """
        # Check if user exists
        user = self._users.get(credentials.email)
        if not user:
            raise ValueError("Invalid credentials")
        
        # Verify password
        if not self._verify_password(credentials.password, user["hashed_password"]):
            raise ValueError("Invalid credentials")
        
        # Generate JWT token
        token, expires_at = self._generate_jwt_token(user["user_id"], user["email"])
        
        return AuthResponse(
            user_id=user["user_id"],
            email=user["email"],
            token=token,
            expires_at=expires_at.isoformat()
        )
    
    async def logout(self, token: str) -> bool:
        """Invalidate a token by adding it to blacklist"""
        self._tokens_blacklist.add(token)
        return True
    
    async def verify_token(self, token: str) -> TokenPayload:
        """Verify and decode JWT token"""
        # Check if token is blacklisted
        if token in self._tokens_blacklist:
            raise ValueError("Token has been invalidated")
        
        try:
            # Decode and verify token
            payload = jwt.decode(
                token,
                self.jwt_secret,
                algorithms=[self.jwt_algorithm]
            )
            
            # Check expiration (jwt.decode already checks this, but we do it explicitly)
            exp = payload.get("exp")
            if exp and datetime.utcnow().timestamp() > exp:
                raise ValueError("Token has expired")
            
            return TokenPayload(
                user_id=payload.get("user_id"),
                email=payload.get("email"),
                exp=exp
            )
        except JWTError as e:
            raise ValueError(f"Invalid token: {str(e)}")
        except Exception as e:
            raise ValueError(f"Token verification failed: {str(e)}")
