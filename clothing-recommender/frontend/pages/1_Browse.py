"""
pages/1_Browse.py — Product catalogue with search, filters and product detail.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api_client import get_products, get_product, add_wishlist, buy_product, rate_product, log_interaction
import requests

st.set_page_config(page_title="Browse — FashionAI", page_icon="🛍️", layout="wide")

# ── Auth guard ────────────────────────────────────────────────────────────────
if "token" not in st.session_state:
    st.warning("⚠️ Please login first.")
    st.stop()

TOKEN   = st.session_state["token"]
USER_ID = st.session_state["user_id"]

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.product-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 14px; padding: 1rem; margin-bottom: 1rem;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.product-card:hover { transform: translateY(-3px); border-color: rgba(167,139,250,0.5); }
.price-tag { color: #a78bfa; font-size: 1.1rem; font-weight: 700; }
.category-badge {
    display: inline-block; background: rgba(167,139,250,0.15);
    color: #a78bfa; padding: 2px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 600;
}
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #a21caf) !important;
    color: white !important; border: none !important; border-radius: 8px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("🛍️ Browse Products")

# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🔍 Filters")
    search    = st.text_input("Search", placeholder="jacket, Nike, red...")
    category  = st.text_input("Category", placeholder="Jeans, Dresses...")
    brand     = st.text_input("Brand", placeholder="Zara, Nike...")
    color     = st.text_input("Color", placeholder="Black, Blue...")
    size      = st.text_input("Size", placeholder="S, M, L, XL...")
    min_price = st.number_input("Min Price ($)", min_value=0.0, value=0.0, step=5.0)
    max_price = st.number_input("Max Price ($)", min_value=0.0, value=2000.0, step=10.0)
    apply     = st.button("Apply Filters", use_container_width=True)

# ── Fetch Products ────────────────────────────────────────────────────────────
params: dict = {}
if search:    params["search"]    = search
if category:  params["category"]  = category
if brand:     params["brand"]     = brand
if color:     params["color"]     = color
if size:      params["size"]      = size
if min_price: params["min_price"] = min_price
if max_price < 2000: params["max_price"] = max_price

with st.spinner("Loading products..."):
    resp = get_products(TOKEN, params)

if resp.status_code != 200:
    st.error("Failed to load products. Is the backend running?")
    st.stop()

products = resp.json()

if not products:
    st.info("No products match your filters. Try adjusting the search criteria.")
    st.stop()

st.caption(f"Showing **{len(products)}** products")

# ── Product Grid ──────────────────────────────────────────────────────────────
# Check if a product is selected for detail view
if "selected_product" in st.session_state:
    p = st.session_state["selected_product"]
    if st.button("← Back to Browse"):
        del st.session_state["selected_product"]
        st.rerun()
    st.divider()
    col_img, col_info = st.columns([1, 2])
    with col_img:
        if p.get("image_url"):
            st.image(p["image_url"], use_container_width=True)
    with col_info:
        st.markdown(f"### {p['product_name']}")
        st.markdown(f'<span class="category-badge">{p["category"]}</span>', unsafe_allow_html=True)
        st.markdown(f"**Brand:** {p.get('brand','—')}  |  **Color:** {p.get('color','—')}  |  **Size:** {p.get('size','—')}")
        st.markdown(f'<span class="price-tag">${p["price"]}</span>', unsafe_allow_html=True)
        st.write(p.get("description", ""))

        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("❤️ Wishlist", key="wl_btn"):
                r = add_wishlist(TOKEN, p["id"])
                if r.status_code == 201:
                    st.success("Added to wishlist!")
                elif r.status_code == 409:
                    st.info("Already in wishlist.")
                else:
                    st.error("Error adding to wishlist.")
        with c2:
            if st.button("🛒 Buy Now", key="buy_btn"):
                r = buy_product(TOKEN, p["id"])
                if r.status_code == 201:
                    st.success("Purchase recorded!")
                else:
                    st.error("Purchase failed.")
        with c3:
            stars = st.select_slider("Rate", options=[1,2,3,4,5], value=5, key="rating_slider")
            if st.button("⭐ Rate", key="rate_btn"):
                r = rate_product(TOKEN, p["id"], stars)
                if r.status_code in (200, 201):
                    st.success(f"Rated {stars}★")
                else:
                    st.error("Rating failed.")
else:
    # Grid layout — 4 columns
    for row_start in range(0, len(products), 4):
        cols = st.columns(4)
        for i, col in enumerate(cols):
            idx = row_start + i
            if idx >= len(products):
                break
            p = products[idx]
            with col:
                with st.container():
                    if p.get("image_url"):
                        st.image(p["image_url"], use_container_width=True)
                    st.markdown(f"**{p['product_name']}**")
                    st.markdown(f'<span class="category-badge">{p["category"]}</span>', unsafe_allow_html=True)
                    st.markdown(f'<span class="price-tag">${p["price"]}</span>', unsafe_allow_html=True)
                    if st.button("View Details", key=f"view_{p['id']}"):
                        st.session_state["selected_product"] = p
                        # Log view interaction
                        try:
                            log_interaction(TOKEN, p["id"], "view")
                        except Exception:
                            pass
                        st.rerun()
