from datetime import date
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserCreateSchema(BaseModel):
    email: EmailStr
    password: str


class UserUpdateSchema(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    info: Optional[str] = None
    birth_date: Optional[date] = None

    class Config:
        from_attributes = True


class UserReadSchema(BaseModel):
    id: int
    email: EmailStr
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    info: Optional[str] = None
    birth_date: Optional[date] = None
    avatar: Optional[str] = None

    class Config:
        from_attributes = True


class TokenBaseSchema(BaseModel):
    access_token: str
    token_type: str
