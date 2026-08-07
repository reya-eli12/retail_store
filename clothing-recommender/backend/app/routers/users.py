"""
routers/users.py
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict

from app.schemas.user import ProfileUpdate, ProfileOut
from app.auth.verify_jwt import get_current_user_id, get_current_user
from app.supabase_client import supabase

router = APIRouter(prefix="/api", tags=["Users"])

@router.put("/profile/{target_user_id}", response_model=ProfileOut)
def update_profile(
    target_user_id: str,
    payload: ProfileUpdate,
    user_id: str = Depends(get_current_user_id),
):
    current_profile = get_current_user(user_id)
    
    if current_profile["id"] != target_user_id and current_profile.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    update_data = payload.model_dump(exclude_none=True)
    if not update_data:
        # Nothing to update
        return get_current_user(target_user_id)

    response = supabase.table("profiles").update(update_data).eq("id", target_user_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="User profile not found")

    return response.data[0]
