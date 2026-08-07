"""
schemas/user.py
---------------
Since Supabase manages auth, we only need to return the Profile out.
Updates to profiles go through PUT /api/profile/{id}.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ProfileOut(BaseModel):
    id: str
    name: Optional[str]
    gender: Optional[str]
    age: Optional[int]
    role: str
    created_at: datetime

class ProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    gender: Optional[str] = None
    age: Optional[int] = Field(None, ge=1, le=120)
