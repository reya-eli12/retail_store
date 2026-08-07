"""
routers/interactions.py
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List

from app.schemas.interaction import (
    WishlistAdd, WishlistOut,
    RatingCreate, RatingOut,
    InteractionCreate, InteractionOut,
    PurchaseOut, PurchaseCreate,
)
from app.auth.verify_jwt import get_current_user_id
from app.services.recommender import recommender
from app.supabase_client import supabase

router = APIRouter(prefix="/api", tags=["Interactions"])

@router.post("/wishlist", response_model=WishlistOut, status_code=201)
def add_to_wishlist(
    payload: WishlistAdd,
    user_id: str = Depends(get_current_user_id),
):
    # RLS ensures user_id matches their own token if they pass it, 
    # but we force it to the token's user_id for safety.
    
    # Check if already exists
    existing = supabase.table("wishlist").select("*").eq("user_id", user_id).eq("product_id", payload.product_id).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail="Already in wishlist")

    response = supabase.table("wishlist").insert({
        "user_id": user_id,
        "product_id": payload.product_id
    }).execute()
    
    _log_interaction(user_id, payload.product_id, "click")
    return response.data[0]

@router.delete("/wishlist/{wishlist_id}", status_code=204)
def remove_from_wishlist(
    wishlist_id: int,
    user_id: str = Depends(get_current_user_id),
):
    # The RLS policy "own wishlist" ensures they can only delete their own
    # But supabase-py service role bypasses RLS! Wait, we are using the service role client here.
    # So we must manually enforce user_id matching.
    item = supabase.table("wishlist").select("*").eq("id", wishlist_id).execute()
    if not item.data:
        raise HTTPException(status_code=404, detail="Wishlist item not found")
    
    if item.data[0]["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    supabase.table("wishlist").delete().eq("id", wishlist_id).execute()

@router.get("/wishlist/{target_user_id}", response_model=List[WishlistOut])
def get_wishlist(
    target_user_id: str,
    user_id: str = Depends(get_current_user_id),
):
    if target_user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
        
    # We fetch wishlist and products. Supabase supports joining via select("*, product:products(*)")
    response = supabase.table("wishlist").select("*, product:products(*)").eq("user_id", user_id).execute()
    return response.data

@router.post("/purchase", response_model=PurchaseOut, status_code=201)
def add_purchase(
    payload: PurchaseCreate,
    user_id: str = Depends(get_current_user_id),
):
    response = supabase.table("purchase_history").insert({
        "user_id": user_id,
        "product_id": payload.product_id
    }).execute()
    
    _log_interaction(user_id, payload.product_id, "click")
    recommender.invalidate_user_cache(user_id)
    return response.data[0]

@router.get("/history/{target_user_id}", response_model=List[PurchaseOut])
def get_history(
    target_user_id: str,
    user_id: str = Depends(get_current_user_id),
):
    if target_user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
        
    response = supabase.table("purchase_history").select("*, product:products(*)").eq("user_id", user_id).order("purchase_date", desc=True).execute()
    return response.data

@router.post("/rating", response_model=RatingOut, status_code=201)
def create_or_update_rating(
    payload: RatingCreate,
    user_id: str = Depends(get_current_user_id),
):
    existing = supabase.table("ratings").select("*").eq("user_id", user_id).eq("product_id", payload.product_id).execute()

    if existing.data:
        response = supabase.table("ratings").update({"rating": payload.rating}).eq("id", existing.data[0]["id"]).execute()
    else:
        response = supabase.table("ratings").insert({
            "user_id": user_id,
            "product_id": payload.product_id,
            "rating": payload.rating
        }).execute()

    recommender.invalidate_user_cache(user_id)
    return response.data[0]

@router.post("/interaction", response_model=InteractionOut, status_code=201)
def log_interaction(
    payload: InteractionCreate,
    user_id: str = Depends(get_current_user_id),
):
    resp = _log_interaction(user_id, payload.product_id, payload.interaction_type)
    return resp

def _log_interaction(user_id: str, product_id: int, itype: str):
    response = supabase.table("interactions").insert({
        "user_id": user_id,
        "product_id": product_id,
        "interaction_type": itype
    }).execute()
    return response.data[0]
