from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# Request schema
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None


# Response schema
class TodoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    shared: bool
    owner_id: int

    class Config:
        from_attributes = True