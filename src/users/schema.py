from datetime import date

from pydantic import BaseModel, EmailStr


class UserCreateSchema(BaseModel):
    email: EmailStr
    password: str


class UserUpdateSchema(BaseModel):
    email: EmailStr | None
    first_name: str | None
    last_name: str | None
    info: str | None
    birth_date: date | None
    avatar: str | None

    class Config:
        from_attributes = True


class UserReadSchema(UserUpdateSchema):
    id: int
