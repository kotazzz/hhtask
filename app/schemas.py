from datetime import datetime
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


class ResourceCreate(BaseModel):
	name: str = Field(..., min_length=1, max_length=50)
	description: Optional[str] = Field(None, max_length=500)


class ResourceUpdate(BaseModel):
	name: Optional[str] = Field(None, min_length=1, max_length=50)
	description: Optional[str] = Field(None, max_length=500)


class ResourceResponse(BaseModel):
	id: int
	name: str
	description: Optional[str]
	created_at: datetime
	updated_at: datetime


class ResourceListResponse(BaseModel):
	total: int
	limit: int
	offset: int
	items: list[ResourceResponse]


class RoleCreate(BaseModel):
	name: str = Field(..., min_length=1, max_length=50)
	description: Optional[str] = Field(None, max_length=500)


class RoleUpdate(BaseModel):
	name: Optional[str] = Field(None, min_length=1, max_length=50)
	description: Optional[str] = Field(None, max_length=500)


class RoleResponse(BaseModel):
	id: int
	name: str
	description: Optional[str]
	created_at: datetime
	updated_at: datetime


class RoleListResponse(BaseModel):
	total: int
	limit: int
	offset: int
	items: list[RoleResponse]


class PermissionCreate(BaseModel):
	role_id: int
	resource_id: int
	actions: int


class PermissionUpdate(BaseModel):
	role_id: Optional[int] = None
	resource_id: Optional[int] = None
	actions: Optional[int] = None


class PermissionResponse(BaseModel):
	id: int
	role_id: int
	resource_id: int
	actions: int
	created_at: datetime
	updated_at: datetime


class PermissionListResponse(BaseModel):
	total: int
	limit: int
	offset: int
	items: list[PermissionResponse]


class UserAdminCreate(BaseModel):
	username: str = Field(..., min_length=3, max_length=50)
	email: EmailStr
	password: str = Field(..., min_length=6, max_length=128)
	role_id: int
	is_active: bool = True


class UserAdminUpdate(BaseModel):
	username: Optional[str] = Field(None, min_length=3, max_length=50)
	email: Optional[EmailStr] = None
	password: Optional[str] = Field(None, min_length=6, max_length=128)
	role_id: Optional[int] = None
	is_active: Optional[bool] = None


class UserAdminResponse(BaseModel):
	id: int
	username: str
	email: EmailStr
	role_id: int
	role_name: str
	is_active: bool
	created_at: datetime
	updated_at: datetime


class UserAdminListResponse(BaseModel):
	total: int
	limit: int
	offset: int
	items: list[UserAdminResponse]
