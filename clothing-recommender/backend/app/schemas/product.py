"""
schemas/product.py
"""
from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal
from datetime import datetime

class ProductCreate(BaseModel):
    product_name: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=1, max_length=100)
    brand: Optional[str] = Field(None, max_length=100)
    color: Optional[str] = Field(None, max_length=50)
    size: Optional[str] = Field(None, max_length=20)
    price: Decimal = Field(..., ge=0)
    description: Optional[str] = None
    image_url: Optional[str] = Field(None, max_length=255)

class ProductUpdate(BaseModel):
    product_name: Optional[str] = Field(None, min_length=2, max_length=200)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    brand: Optional[str] = None
    color: Optional[str] = None
    size: Optional[str] = None
    price: Optional[Decimal] = Field(None, ge=0)
    description: Optional[str] = None
    image_url: Optional[str] = None

class ProductOut(BaseModel):
    id: int
    product_name: str
    category: Optional[str]
    brand: Optional[str]
    color: Optional[str]
    size: Optional[str]
    price: Optional[Decimal]
    description: Optional[str]
    image_url: Optional[str]
    created_at: datetime
