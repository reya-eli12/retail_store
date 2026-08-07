"""
pages/5_Admin.py — Admin panel (product CRUD, user list, analytics charts).
Gated by role == 'admin'.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api_client import (
    admin_get_users, admin_get_analytics,
    admin_create_product, admin_update_product, admin_delete_product,
)
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Admin — FashionAI", page_icon="⚙️", layout="wide")

# ── Auth + role guard ─────────────────────────────────────────────────────────
if "token" not in st.session_state:
    st.warning("⚠️ Please login first.")
    st.stop()
if st.session_state.get("role") != "admin":
    st.error("🔒 Access denied. Admin privileges required.")
    st.stop()

TOKEN = st.session_state["token"]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.metric-card {
    background: rgba(124,58,237,0.15); border: 1px solid rgba(124,58,237,0.3);
    border-radius: 12px; padding: 1rem; text-align: center;
}
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #a21caf) !important;
    color: white !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("⚙️ Admin Panel")

tab_analytics, tab_products, tab_users = st.tabs(["📊 Analytics", "📦 Products", "👥 Users"])

# ─── Analytics Tab ────────────────────────────────────────────────────────────
with tab_analytics:
    with st.spinner("Loading analytics..."):
        resp = admin_get_analytics(TOKEN)
    if resp.status_code != 200:
        st.error("Failed to load analytics.")
    else:
        data = resp.json()
        summary = data["summary"]

        # KPI row
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("👥 Users",        summary["total_users"])
        c2.metric("📦 Products",     summary["total_products"])
        c3.metric("🛒 Purchases",    summary["total_purchases"])
        c4.metric("👁️ Interactions", summary["total_interactions"])
        st.divider()

        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("📂 Category Popularity")
            cat_data = data["category_popularity"]
            if cat_data:
                df_cat = pd.DataFrame(cat_data)
                fig = px.bar(
                    df_cat, x="count", y="category", orientation="h",
                    color="count", color_continuous_scale="Purples",
                    title="Interactions by Category",
                )
                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="white", showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No interaction data yet.")

        with col_right:
            st.subheader("⭐ Top Rated Products")
            rated = data["top_rated_products"]
            if rated:
                df_rated = pd.DataFrame(rated)
                fig2 = px.bar(
                    df_rated, x="avg_rating", y="product_name", orientation="h",
                    color="avg_rating", color_continuous_scale="Purpor",
                    title="Average Rating",
                )
                fig2.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="white", showlegend=False,
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No rating data yet.")

        st.subheader("🛒 Most Purchased Products")
        purchased = data["top_purchased_products"]
        if purchased:
            df_p = pd.DataFrame(purchased)
            fig3 = px.bar(
                df_p, x="purchase_count", y="product_name", orientation="h",
                color="purchase_count", color_continuous_scale="Sunset",
                title="Purchase Count",
            )
            fig3.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="white", showlegend=False,
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No purchase data yet.")

# ─── Products Tab ─────────────────────────────────────────────────────────────
with tab_products:
    st.subheader("➕ Add New Product")
    with st.form("add_product"):
        col1, col2 = st.columns(2)
        with col1:
            name     = st.text_input("Product Name *")
            category = st.text_input("Category *")
            brand    = st.text_input("Brand")
            color    = st.text_input("Color")
        with col2:
            size     = st.text_input("Size")
            price    = st.number_input("Price ($) *", min_value=0.01, value=29.99, step=0.01)
            image    = st.text_input("Image URL")
        desc     = st.text_area("Description")
        submit   = st.form_submit_button("Create Product", use_container_width=True)

    if submit:
        if not name or not category:
            st.error("Product name and category are required.")
        else:
            payload = {
                "product_name": name, "category": category,
                "brand": brand or None, "color": color or None,
                "size": size or None, "price": price,
                "description": desc or None, "image_url": image or None,
            }
            resp = admin_create_product(TOKEN, payload)
            if resp.status_code == 201:
                st.success(f"✅ Created: {name}")
            else:
                st.error(f"Failed: {resp.json().get('detail','Unknown')}")

    st.divider()
    st.subheader("🗑️ Delete Product by ID")
    del_id = st.number_input("Product ID to delete", min_value=1, step=1, key="del_id")
    if st.button("Delete Product", key="del_btn"):
        resp = admin_delete_product(TOKEN, int(del_id))
        if resp.status_code == 204:
            st.success(f"Product {del_id} deleted.")
        else:
            st.error(f"Failed: {resp.text}")

# ─── Users Tab ────────────────────────────────────────────────────────────────
with tab_users:
    with st.spinner("Loading users..."):
        resp = admin_get_users(TOKEN)
    if resp.status_code != 200:
        st.error("Failed to load users.")
    else:
        users = resp.json()
        st.caption(f"**{len(users)}** registered users")
        df_users = pd.DataFrame([
            {
                "ID":         u["id"],
                "Name":       u.get("name") or "—",
                "Gender":     u.get("gender") or "—",
                "Age":        u.get("age") or "—",
                "Role":       u["role"],
                "Joined":     u["created_at"][:10] if u.get("created_at") else "—",
            }
            for u in users
        ])
        st.dataframe(df_users, use_container_width=True)
