from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
	username: str = Field(..., min_length=3, max_length=50)
	email: EmailStr
	password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
	username: str = Field(..., min_length=3, max_length=50)
	password: str = Field(..., min_length=6, max_length=128)


class TokenResponse(BaseModel):
	access_token: str
	refresh_token: str
	token_type: str = "bearer"


class ProfileResponse(BaseModel):
	id: int
	username: str
	email: EmailStr
	is_active: bool
	role: str


class ProfileUpdateRequest(BaseModel):
	username: Optional[str] = Field(None, min_length=3, max_length=50)
	email: Optional[EmailStr] = None


class ChangePasswordRequest(BaseModel):
	current_password: str = Field(..., min_length=6, max_length=128)
	new_password: str = Field(..., min_length=6, max_length=128)


class RefreshRequest(BaseModel):
	refresh_token: str = Field(..., min_length=10)
