import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

# Allow missing credentials for testing
if url and key:
    supabase: Client = create_client(url, key)
else:
    supabase = None

def get_supabase_client() -> Client:
    if not supabase:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
    return supabase