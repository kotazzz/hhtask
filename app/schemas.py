from datetime import datetime
from typing import Optional, TypeVar, Generic
from pydantic import BaseModel, EmailStr, Field

class Timestamped(BaseModel):
    created_at: datetime
    updated_at: datetime

class DBModel(Timestamped):
    """Базовая модель для ответов из БД, содержащая ID и таймштампы"""
    id: int

class NamedBase(BaseModel):
    """Миксин для сущностей с именем и описанием (Create/Response)"""
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=500)

class NamedUpdateBase(BaseModel):
    """Миксин для обновления сущностей с именем и описанием"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=500)
class Paginated[T](BaseModel):
    total: int
    limit: int
    offset: int
    items: list[T]

class AuthBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)

class RegisterRequest(AuthBase):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)

class LoginRequest(AuthBase):
    password: str = Field(..., min_length=6, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class ProfileResponse(AuthBase):
    id: int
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

class ResourceCreate(NamedBase):
    pass

class ResourceUpdate(NamedUpdateBase):
    pass

class ResourceResponse(NamedBase, DBModel):
    user_actions: Optional[int] = None

class RoleCreate(NamedBase):
    pass

class RoleUpdate(NamedUpdateBase):
    pass

class RoleResponse(NamedBase, DBModel):
    pass

class PermissionBase(BaseModel):
    role_id: int
    resource_id: int
    actions: int

class PermissionCreate(PermissionBase):
    pass

class PermissionUpdate(BaseModel):
    role_id: Optional[int] = None
    resource_id: Optional[int] = None
    actions: Optional[int] = None

class PermissionResponse(PermissionBase, DBModel):
    pass

class UserAdminBase(AuthBase):
    email: EmailStr
    role_id: int
    is_active: bool = True

class UserAdminCreate(UserAdminBase):
    password: str = Field(..., min_length=6, max_length=128)

class UserAdminUpdate(ProfileUpdateRequest):
    """Наследуем username/email от профиля, добавляем админские поля"""
    password: Optional[str] = Field(None, min_length=6, max_length=128)
    role_id: Optional[int] = None
    is_active: Optional[bool] = None

class UserAdminResponse(UserAdminBase, DBModel):
    role_name: str

ResourceListResponse = Paginated[ResourceResponse]
RoleListResponse = Paginated[RoleResponse]
PermissionListResponse = Paginated[PermissionResponse]
UserAdminListResponse = Paginated[UserAdminResponse]


class PermissionActionSchema(BaseModel):
    value: int
    label: str
    key: str


class PermissionActionsResponse(BaseModel):
    actions: list[PermissionActionSchema]

class ResourceItem(BaseModel):
    id: int
    name: str
    value: str
    resource_id: int
    extra_info: Optional[str] = None

class ResourceItemCreate(BaseModel):
    name: str
    value: str

class ResourceItemListResponse(Paginated[ResourceItem]):
    pass