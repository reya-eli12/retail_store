"""
streamlit_app.py — Main entry point (Login/Register via Supabase Auth)
"""
import streamlit as st
from supabase_client import supabase_auth
from api_client import get_profile

st.set_page_config(page_title="FashionAI — Login", page_icon="🛍️", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.main { background: #0f172a; color: #f8fafc; }
h1, h2, h3 { color: #f8fafc; font-weight: 700; }
.stButton > button {
    background: linear-gradient(135deg, #3b82f6, #8b5cf6) !important;
    color: white !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important;
    transition: all 0.2s ease;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3); }
</style>
""", unsafe_allow_html=True)

st.title("✨ FashionAI")
st.subheader("Your AI Personal Stylist")

# Session state initialization
if "token" not in st.session_state:
    st.session_state["token"] = None
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "role" not in st.session_state:
    st.session_state["role"] = None
if "user" not in st.session_state:
    st.session_state["user"] = None

def load_user_profile(token: str, user_id: str):
    profile = get_profile(token, user_id)
    if profile:
        st.session_state["user"] = profile
        st.session_state["role"] = profile.get("role", "user")

if st.session_state["token"]:
    st.success("✅ Logged in successfully!")
    st.write(f"Welcome back! Use the sidebar to navigate.")
    if st.button("Logout", key="logout_btn"):
        supabase_auth.auth.sign_out()
        st.session_state["token"] = None
        st.session_state["user_id"] = None
        st.session_state["role"] = None
        st.session_state["user"] = None
        st.rerun()
    st.stop()

tab_login, tab_register = st.tabs(["🔒 Login", "📝 Register"])

with tab_login:
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="user@example.com")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In", use_container_width=True)
        
        if submitted:
            try:
                # Login directly via Supabase Auth
                res = supabase_auth.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state["token"] = res.session.access_token
                st.session_state["user_id"] = res.user.id
                
                # Fetch profile from backend using the JWT
                load_user_profile(res.session.access_token, res.user.id)
                st.rerun()
            except Exception as e:
                st.error(f"Login failed: {str(e)}")

with tab_register:
    with st.form("register_form"):
        r_name = st.text_input("Full Name *")
        r_email = st.text_input("Email *")
        r_password = st.text_input("Password *", type="password")
        r_gender = st.selectbox("Gender", ["Male", "Female", "Non-binary", "Prefer not to say"])
        r_age = st.number_input("Age", min_value=10, max_value=120, value=25)
        
        r_submitted = st.form_submit_button("Create Account", use_container_width=True)
        
        if r_submitted:
            if not r_email or not r_password or not r_name:
                st.error("Name, Email and Password are required.")
            else:
                try:
                    # Register via Supabase Auth
                    # The trigger handle_new_user in Postgres will create the profile row
                    res = supabase_auth.auth.sign_up({
                        "email": r_email,
                        "password": r_password,
                        "options": {
                            "data": {
                                "name": r_name
                            }
                        }
                    })
                    
                    if res.user:
                        st.success("✅ Account created! You can now log in.")
                        # Optionally, we can also set the session token right away if Supabase returns it
                        if res.session:
                            st.session_state["token"] = res.session.access_token
                            st.session_state["user_id"] = res.user.id
                            load_user_profile(res.session.access_token, res.user.id)
                            st.rerun()
                    else:
                        st.warning("Please check your email to verify your account before logging in.")
                except Exception as e:
                    st.error(f"Registration failed: {str(e)}")
