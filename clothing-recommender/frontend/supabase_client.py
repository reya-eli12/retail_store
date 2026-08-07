"""
supabase_client.py (Frontend)
-----------------------------
Initializes the Supabase client using the ANON key.
This is safe for the frontend and is used exclusively for Authentication
(Sign Up / Sign In).

Data fetching is still routed through the FastAPI backend via api_client.py.
"""

import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Load .env from the backend folder for local dev convenience
# In production, these would be provided to Streamlit directly
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_ANON_KEY:
    print("WARNING: SUPABASE_URL or SUPABASE_ANON_KEY is missing.")

# Singleton client for frontend auth
supabase_auth: Client = create_client(SUPABASE_URL or "", SUPABASE_ANON_KEY or "")
