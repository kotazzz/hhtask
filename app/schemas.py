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
