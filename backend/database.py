import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

url: str = os.getenv("SUPABASE_URL")

# Prefer Service Role Key for Backend operations (Bypasses RLS)
service_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if service_key:
    print("DEBUG: Using Supabase SERVICE_ROLE_KEY (Admin Mode)")
    supabase: Client = create_client(url, service_key)
else:
    print("WARNING: Using Supabase ANON KEY. Database writes might fail due to RLS if not authenticated.")
    supabase: Client = create_client(url, key)
