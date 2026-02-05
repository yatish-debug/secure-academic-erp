from datetime import datetime

from pydantic import EmailStr

from app.models.user import RoleEnum
from app.schemas.base import SchemaBase


class UserCreate(SchemaBase):
    email: EmailStr
    password: str
    full_name: str
    role: RoleEnum


class UserUpdate(SchemaBase):
    full_name: str | None = None
    role: RoleEnum | None = None
    is_active: bool | None = None


class UserOut(SchemaBase):
    id: int
    email: EmailStr
    full_name: str
    role: RoleEnum
    is_active: bool
    last_login_at: datetime | None = None