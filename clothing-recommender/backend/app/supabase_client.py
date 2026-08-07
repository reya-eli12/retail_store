"""
supabase_client.py (Backend)
----------------------------
Initializes the Supabase client using the SERVICE ROLE key.
This bypasses Row Level Security (RLS) so the backend can manage products,
read aggregate data, etc.

DO NOT import this in the frontend or expose the service role key.
"""

import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    # Just a warning during dev, but should fail in prod if missing
    print("WARNING: SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY is missing.")

# Singleton client for backend
supabase: Client = create_client(SUPABASE_URL or "", SUPABASE_KEY or "")
