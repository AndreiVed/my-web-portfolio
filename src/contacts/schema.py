from typing import Optional

from pydantic import BaseModel


class ContactCreateSchema(BaseModel):
    type: str
    value: str


class ContactUpdateSchema(BaseModel):
    type: Optional[str] = None
    value: Optional[str] = None


class ContactReadSchema(BaseModel):
    id: int
    type: str
    value: str
    user_id: int

    class Config:
        from_attributes = True