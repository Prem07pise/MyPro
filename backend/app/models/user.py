from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserLogin(UserBase):
    password: str


class User(UserBase):
    user_id: str
    created_at: datetime
    
    model_config = {"from_attributes": True}


class TokenPayload(BaseModel):
    user_id: str
    email: str
    exp: int


class AuthResponse(BaseModel):
    user_id: str
    email: str
    token: str
    expires_at: str
