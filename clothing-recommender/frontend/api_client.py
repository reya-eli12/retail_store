"""
api_client.py
-------------
Wraps calls to the FastAPI backend, attaching the Supabase Bearer token.
"""
import requests
import os
from dotenv import load_dotenv

# Try to load env for local dev (if Streamlit isn't passing it natively)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api")

def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}

# --- Products ---
def get_products(token: str, params: dict = None):
    return requests.get(f"{BASE_URL}/products", headers=_headers(token), params=params)

def get_product(token: str, product_id: int):
    return requests.get(f"{BASE_URL}/products/{product_id}", headers=_headers(token))

def get_recommendations(token: str, user_id: str):
    return requests.get(f"{BASE_URL}/recommendations/{user_id}", headers=_headers(token))

# --- Interactions ---
def log_interaction(token: str, product_id: int, interaction_type: str):
    return requests.post(f"{BASE_URL}/interaction", headers=_headers(token), json={
        "product_id": product_id,
        "interaction_type": interaction_type
    })

def add_wishlist(token: str, product_id: int):
    return requests.post(f"{BASE_URL}/wishlist", headers=_headers(token), json={"product_id": product_id})

def get_wishlist(token: str, user_id: str):
    return requests.get(f"{BASE_URL}/wishlist/{user_id}", headers=_headers(token))

def remove_wishlist(token: str, wishlist_id: int):
    return requests.delete(f"{BASE_URL}/wishlist/{wishlist_id}", headers=_headers(token))

def buy_product(token: str, product_id: int):
    return requests.post(f"{BASE_URL}/purchase", headers=_headers(token), json={"product_id": product_id})

def get_history(token: str, user_id: str):
    return requests.get(f"{BASE_URL}/history/{user_id}", headers=_headers(token))

def rate_product(token: str, product_id: int, rating: int):
    return requests.post(f"{BASE_URL}/rating", headers=_headers(token), json={"product_id": product_id, "rating": rating})

# --- Profile ---
def update_profile(token: str, user_id: str, payload: dict):
    return requests.put(f"{BASE_URL}/profile/{user_id}", headers=_headers(token), json=payload)

def get_profile(token: str, user_id: str):
    # We fetch profile via a dummy update or by adding a GET /profile endpoint.
    # Since we don't have a GET /profile yet, we can do an empty PUT to get it.
    resp = requests.put(f"{BASE_URL}/profile/{user_id}", headers=_headers(token), json={})
    if resp.status_code == 200:
        return resp.json()
    return None

# --- Admin ---
def admin_get_users(token: str):
    return requests.get(f"{BASE_URL}/admin/users", headers=_headers(token))

def admin_get_analytics(token: str):
    return requests.get(f"{BASE_URL}/admin/analytics", headers=_headers(token))

def admin_create_product(token: str, payload: dict):
    return requests.post(f"{BASE_URL}/admin/products", headers=_headers(token), json=payload)

def admin_update_product(token: str, product_id: int, payload: dict):
    return requests.put(f"{BASE_URL}/admin/products/{product_id}", headers=_headers(token), json=payload)

def admin_delete_product(token: str, product_id: int):
    return requests.delete(f"{BASE_URL}/admin/products/{product_id}", headers=_headers(token))
