"""
routers/admin.py
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from app.schemas.product import ProductCreate, ProductUpdate, ProductOut
from app.schemas.user import ProfileOut
from app.auth.verify_jwt import require_admin
from app.services.recommender import recommender
from app.supabase_client import supabase

router = APIRouter(prefix="/api/admin", tags=["Admin"])

@router.post("/products", response_model=ProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    _=Depends(require_admin),
):
    response = supabase.table("products").insert(payload.model_dump()).execute()
    recommender.invalidate_product_cache()
    return response.data[0]

@router.put("/products/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    _=Depends(require_admin),
):
    update_data = payload.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No data provided for update")

    response = supabase.table("products").update(update_data).eq("id", product_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Product not found")

    recommender.invalidate_product_cache()
    return response.data[0]

@router.delete("/products/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    _=Depends(require_admin),
):
    response = supabase.table("products").delete().eq("id", product_id).execute()
    if not response.data:
        # Depending on Supabase settings, returning data on delete might require returning=minimal
        # But generally if we can't find it we might not know unless we select first
        pass
    recommender.invalidate_product_cache()

@router.get("/users", response_model=List[ProfileOut])
def list_users(
    _=Depends(require_admin),
):
    response = supabase.table("profiles").select("*").execute()
    return response.data

@router.get("/analytics")
def get_analytics(
    _=Depends(require_admin),
) -> Dict[str, Any]:
    # Since we can't easily do complex aggregations via the REST API with supabase-py 
    # without defining RPC functions or doing it in memory, we will do it in memory for now.
    # In a real app with large data, we would create a Postgres function (RPC) for these stats.
    
    products_resp = supabase.table("products").select("id, category, product_name").execute()
    products = {p["id"]: p for p in products_resp.data}
    
    users_resp = supabase.table("profiles").select("id").execute()
    
    interactions_resp = supabase.table("interactions").select("product_id").execute()
    purchases_resp = supabase.table("purchase_history").select("product_id").execute()
    ratings_resp = supabase.table("ratings").select("product_id, rating").execute()

    total_users = len(users_resp.data)
    total_products = len(products)
    total_purchases = len(purchases_resp.data)
    total_interactions = len(interactions_resp.data)

    # Category popularity
    cat_counts = {}
    for i in interactions_resp.data:
        pid = i["product_id"]
        if pid in products:
            cat = products[pid]["category"]
            cat_counts[cat] = cat_counts.get(cat, 0) + 1
    
    cat_popularity = [{"category": k, "count": v} for k, v in sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)[:10]]

    # Most rated products
    rating_stats = {}
    for r in ratings_resp.data:
        pid = r["product_id"]
        rating_stats.setdefault(pid, []).append(r["rating"])
    
    top_rated = []
    for pid, scores in rating_stats.items():
        if pid in products:
            top_rated.append({
                "product_id": pid,
                "product_name": products[pid]["product_name"],
                "avg_rating": round(sum(scores) / len(scores), 2),
                "rating_count": len(scores)
            })
    top_rated.sort(key=lambda x: x["avg_rating"], reverse=True)
    top_rated = top_rated[:10]

    # Most purchased
    purchase_counts = {}
    for p in purchases_resp.data:
        pid = p["product_id"]
        purchase_counts[pid] = purchase_counts.get(pid, 0) + 1
    
    top_purchased = []
    for pid, count in purchase_counts.items():
        if pid in products:
            top_purchased.append({
                "product_id": pid,
                "product_name": products[pid]["product_name"],
                "purchase_count": count
            })
    top_purchased.sort(key=lambda x: x["purchase_count"], reverse=True)
    top_purchased = top_purchased[:10]

    return {
        "summary": {
            "total_users": total_users,
            "total_products": total_products,
            "total_purchases": total_purchases,
            "total_interactions": total_interactions,
        },
        "category_popularity": cat_popularity,
        "top_rated_products": top_rated,
        "top_purchased_products": top_purchased,
    }
