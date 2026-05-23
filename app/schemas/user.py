from pydantic import BaseModel, EmailStr
from typing import Optional


# Request schema for registration
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


# Response schema
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool

    class Config:
        from_attributes = True