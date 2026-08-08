import os

from dotenv import load_dotenv
from supabase import Client, create_client

print("1. Before load_dotenv")

load_dotenv()

print("2. After load_dotenv")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

print("3. URL:", SUPABASE_URL)
print("4. KEY exists:", SUPABASE_KEY is not None)

print("5. Before create_client")

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

print("6. Client created")