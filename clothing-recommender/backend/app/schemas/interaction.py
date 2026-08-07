"""
schemas/interaction.py
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime
from app.schemas.product import ProductOut

class WishlistAdd(BaseModel):
    product_id: int

class WishlistOut(BaseModel):
    id: int
    user_id: str
    product_id: int
    created_at: datetime
    product: Optional[ProductOut] = None

class RatingCreate(BaseModel):
    product_id: int
    rating: int = Field(..., ge=1, le=5)

class RatingOut(BaseModel):
    id: int
    user_id: str
    product_id: int
    rating: int
    created_at: datetime

class InteractionCreate(BaseModel):
    product_id: int
    interaction_type: Literal["view", "click", "search"]

class InteractionOut(BaseModel):
    id: int
    user_id: str
    product_id: int
    interaction_type: str
    created_at: datetime

class PurchaseOut(BaseModel):
    id: int
    user_id: str
    product_id: int
    purchase_date: datetime
    product: Optional[ProductOut] = None

class PurchaseCreate(BaseModel):
    product_id: int
