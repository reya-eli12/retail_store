"""
pages/4_Profile.py — Purchase history + edit profile.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from api_client import get_history, update_profile

st.set_page_config(page_title="Profile — FashionAI", page_icon="👤", layout="wide")

if "token" not in st.session_state:
    st.warning("⚠️ Please login first.")
    st.stop()

TOKEN   = st.session_state["token"]
USER_ID = st.session_state["user_id"]
user    = st.session_state.get("user", {})

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.price-tag { color: #a78bfa; font-size: 1rem; font-weight: 700; }
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #a21caf) !important;
    color: white !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("👤 My Profile")

tab_history, tab_edit = st.tabs(["📦 Purchase History", "✏️ Edit Profile"])

with tab_history:
    with st.spinner("Loading purchase history..."):
        resp = get_history(TOKEN, USER_ID)

    if resp.status_code != 200:
        st.error("Failed to load history.")
    else:
        history = resp.json()
        if not history:
            st.info("No purchases yet. Browse and buy some products!")
        else:
            st.caption(f"**{len(history)}** purchases")
            for item in history:
                p = item.get("product") or {}
                cols = st.columns([1, 4, 1])
                with cols[0]:
                    if p.get("image_url"):
                        st.image(p["image_url"], width=80)
                with cols[1]:
                    st.markdown(f"**{p.get('product_name','—')}**")
                    st.caption(f"{p.get('category','—')} • {p.get('brand','—')}")
                    st.caption(f"Purchased: {item['purchase_date'][:10]}")
                with cols[2]:
                    st.markdown(f'<span class="price-tag">${p.get("price","—")}</span>', unsafe_allow_html=True)
                st.divider()

with tab_edit:
    st.subheader("Update your details")
    with st.form("edit_profile"):
        name   = st.text_input("Name",   value=user.get("name", ""))
        gender = st.selectbox(
            "Gender",
            options=["", "Male", "Female", "Non-binary", "Prefer not to say"],
            index=(["", "Male", "Female", "Non-binary", "Prefer not to say"]
                   .index(user.get("gender") or "") if user.get("gender") in
                   ["", "Male", "Female", "Non-binary", "Prefer not to say"] else 0),
        )
        age    = st.number_input("Age", min_value=10, max_value=120, value=user.get("age") or 25)
        save   = st.form_submit_button("Save Changes", use_container_width=True)

    if save:
        payload = {}
        if name:   payload["name"]   = name
        if gender: payload["gender"] = gender
        if age:    payload["age"]    = int(age)
        resp = update_profile(TOKEN, USER_ID, payload)
        if resp.status_code == 200:
            st.session_state["user"] = resp.json()
            st.success("Profile updated!")
        else:
            st.error(f"Update failed: {resp.json().get('detail','Unknown')}")
