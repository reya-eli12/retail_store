"""
pages/3_Wishlist.py — View and manage saved products.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api_client import get_wishlist, remove_wishlist, buy_product

st.set_page_config(page_title="Wishlist — FashionAI", page_icon="❤️", layout="wide")

if "token" not in st.session_state:
    st.warning("⚠️ Please login first.")
    st.stop()

TOKEN   = st.session_state["token"]
USER_ID = st.session_state["user_id"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.price-tag { color: #a78bfa; font-size: 1.1rem; font-weight: 700; }
.stButton > button {
    border-radius: 8px !important; font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("❤️ My Wishlist")

with st.spinner("Loading wishlist..."):
    resp = get_wishlist(TOKEN, USER_ID)

if resp.status_code != 200:
    st.error("Failed to load wishlist.")
    st.stop()

items = resp.json()

if not items:
    st.info("Your wishlist is empty. Browse products and tap ❤️ to save them here!")
    st.stop()

st.caption(f"**{len(items)}** saved items")
st.divider()

for row_start in range(0, len(items), 4):
    cols = st.columns(4)
    for i, col in enumerate(cols):
        idx = row_start + i
        if idx >= len(items):
            break
        item = items[idx]
        p    = item.get("product") or {}
        with col:
            if p.get("image_url"):
                st.image(p["image_url"], use_container_width=True)
            st.markdown(f"**{p.get('product_name','—')}**")
            st.markdown(f"_{p.get('brand','')}_ • {p.get('color','')}")
            st.markdown(f'<span class="price-tag">${p.get("price","—")}</span>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🛒 Buy", key=f"wl_buy_{item['id']}"):
                    r = buy_product(TOKEN, item["product_id"])
                    st.toast("Purchase recorded!" if r.status_code == 201 else "Error")
            with c2:
                if st.button("🗑️ Remove", key=f"wl_del_{item['id']}"):
                    r = remove_wishlist(TOKEN, item["id"])
                    if r.status_code == 204:
                        st.toast("Removed from wishlist")
                        st.rerun()
                    else:
                        st.toast("Error removing item")
