"""
verify_jwt.py
-------------
FastAPI dependencies to validate incoming Supabase JWTs.
Replaces the custom JWT validation from the previous version.
"""

import os
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from dotenv import load_dotenv

from app.supabase_client import supabase

load_dotenv()

# Supabase signs JWTs with this secret
SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "")
bearer_scheme = HTTPBearer()

def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> str:
    """
    Validates the Supabase JWT and returns the user's UUID.
    Does not hit the database, relies on the token signature.
    """
    token = credentials.credentials
    try:
        # Supabase uses HS256 for JWTs
        payload = jwt.decode(
            token,
            SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False}
        )
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: missing sub")
        return user_id
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired token: {str(e)}"
        )

def get_current_user(user_id: str = Depends(get_current_user_id)) -> dict:
    """
    Fetches the user's profile from the 'profiles' table using the service role client.
    Returns the profile dict.
    """
    response = supabase.table("profiles").select("*").eq("id", user_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="User profile not found")
    return response.data[0]

def require_admin(profile: dict = Depends(get_current_user)) -> dict:
    """
    Ensures the user has the 'admin' role.
    """
    if profile.get("role") != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return profile
