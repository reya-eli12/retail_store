"""
routers/products.py
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional

from app.schemas.product import ProductOut
from app.auth.verify_jwt import get_current_user_id
from app.services.recommender import recommender
from app.supabase_client import supabase

router = APIRouter(prefix="/api", tags=["Products"])

@router.get("/products", response_model=List[ProductOut])
def list_products(
    category: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    color: Optional[str] = Query(None),
    size: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    _=Depends(get_current_user_id),
):
    query = supabase.table("products").select("*")

    if category:
        query = query.ilike("category", f"%{category}%")
    if brand:
        query = query.ilike("brand", f"%{brand}%")
    if color:
        query = query.ilike("color", f"%{color}%")
    if size:
        query = query.ilike("size", f"%{size}%")
    if min_price is not None:
        query = query.gte("price", min_price)
    if max_price is not None:
        query = query.lte("price", max_price)
    if search:
        # Supabase provides full-text search or we can use basic ilike
        # For simplicity, using ilike on product_name
        query = query.ilike("product_name", f"%{search}%")

    # The supabase-py client expects limit and offset but range is preferred
    # Using limit() directly
    response = query.order("created_at", desc=True).limit(limit).execute()
    # Note: supabase-py doesn't currently expose offset directly easily without range()
    # If offset is needed, query.range(offset, offset + limit - 1)
    if offset > 0:
        response = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()

    return response.data

@router.get("/products/{product_id}", response_model=ProductOut)
def get_product(
    product_id: int,
    _=Depends(get_current_user_id),
):
    response = supabase.table("products").select("*").eq("id", product_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Product not found")
    return response.data[0]

@router.get("/recommendations/{user_id}", response_model=List[ProductOut])
def get_recommendations(
    user_id: str,
    n: int = Query(10, ge=1, le=50),
    _=Depends(get_current_user_id),
):
    """Return top-N personalised product recommendations for a user."""
    product_ids = recommender.recommend(user_id=user_id, n=n)
    if not product_ids:
        return []
    
    response = supabase.table("products").select("*").in_("id", product_ids).execute()
    products = response.data
    
    # Re-sort to match recommendation ranking
    id_to_product = {p["id"]: p for p in products}
    return [id_to_product[pid] for pid in product_ids if pid in id_to_product]
