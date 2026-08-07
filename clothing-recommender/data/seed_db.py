"""
seed_db.py
----------
Loads data from data/sample_products.csv into the Supabase 'products' table.
Uses the Service Role key from the backend .env.
"""

import sys
import os
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client, Client

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Error: Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY.")
    sys.exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def seed():
    print("Reading sample_products.csv...")
    csv_path = os.path.join(os.path.dirname(__file__), "sample_products.csv")
    df = pd.read_csv(csv_path)

    # Convert dataframe to list of dicts for insert
    # Replace NaN with None
    df = df.where(pd.notnull(df), None)
    
    records = df.to_dict(orient="records")
    
    # Remove 'product_id' since Supabase uses 'id' (auto-generated)
    for r in records:
        if "product_id" in r:
            del r["product_id"]

    print(f"Uploading {len(records)} products to Supabase...")
    try:
        # For idempotency, we could clear the table first, but let's just insert
        # We can delete all first
        # supabase.table("products").delete().neq("id", 0).execute() # deletes all
        
        response = supabase.table("products").insert(records).execute()
        print(f"Successfully inserted {len(response.data)} products.")
    except Exception as e:
        print(f"Error inserting products: {e}")

if __name__ == "__main__":
    seed()
