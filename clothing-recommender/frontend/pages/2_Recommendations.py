"""
pages/2_Recommendations.py — AI-powered personalised product recommendations.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api_client import get_recommendations, add_wishlist, buy_product

st.set_page_config(page_title="Recommendations — FashionAI", page_icon="✨", layout="wide")

if "token" not in st.session_state:
    st.warning("⚠️ Please login first.")
    st.stop()

TOKEN   = st.session_state["token"]
USER_ID = st.session_state["user_id"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.rec-badge {
    background: linear-gradient(135deg,#7c3aed,#a21caf);
    color:white; padding:2px 10px; border-radius:20px; font-size:0.75rem; font-weight:700;
}
.price-tag { color: #a78bfa; font-size: 1.1rem; font-weight: 700; }
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #a21caf) !important;
    color: white !important; border: none !important; border-radius: 8px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("✨ Your Personalised Recommendations")
st.caption("Powered by content-based filtering — products matched to your style profile.")

n = st.slider("Number of recommendations", min_value=5, max_value=30, value=10, step=5)

with st.spinner("🤖 Computing recommendations..."):
    resp = get_recommendations(TOKEN, USER_ID)

if resp.status_code != 200:
    st.error("Failed to load recommendations. Is the backend running?")
    st.stop()

products = resp.json()

if not products:
    st.info(
        "🌟 **No personalised recommendations yet!**\n\n"
        "Browse some products, add items to your wishlist, or rate products you like — "
        "our AI will then curate a personalised feed for you."
    )
    st.stop()

# ── Recommendation grid ───────────────────────────────────────────────────────
st.success(f"🎯 Found **{len(products)}** recommendations just for you!")
st.divider()

products_to_show = products[:n]

for row_start in range(0, len(products_to_show), 4):
    cols = st.columns(4)
    for i, col in enumerate(cols):
        idx = row_start + i
        if idx >= len(products_to_show):
            break
        p = products_to_show[idx]
        with col:
            st.markdown(f'<span class="rec-badge">#{idx+1} Pick</span>', unsafe_allow_html=True)
            if p.get("image_url"):
                st.image(p["image_url"], use_container_width=True)
            st.markdown(f"**{p['product_name']}**")
            st.markdown(f"_{p.get('brand','')}_  •  {p.get('color','')}")
            st.markdown(f'<span class="price-tag">${p["price"]}</span>', unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1:
                if st.button("❤️", key=f"rec_wl_{p['id']}", help="Add to Wishlist"):
                    r = add_wishlist(TOKEN, p["id"])
                    st.toast("Added to wishlist!" if r.status_code == 201 else
                             ("Already in wishlist" if r.status_code == 409 else "Error"))
            with c2:
                if st.button("🛒", key=f"rec_buy_{p['id']}", help="Buy Now"):
                    r = buy_product(TOKEN, p["id"])
                    st.toast("Purchase recorded!" if r.status_code == 201 else "Error")
