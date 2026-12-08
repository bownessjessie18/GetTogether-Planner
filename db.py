import os
from dotenv import load_dotenv
from supabase import create_client, client

load_dotenv(override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing url or key in .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

if __name__ == "__main__":
    # 1. Insert a test event
    insert_res = supabase.table("events").insert({
        "title": "Friday Catch-Up",
        "city": "Brisbane",
        "candidate_dates": ["2026-12-18", "2026-12-19"],
    }).execute()
    print("Inserted:", insert_res.data)

    # 2. Read it back
    read_res = supabase.table("events").select("*").execute()
    print("All events:", read_res.data)