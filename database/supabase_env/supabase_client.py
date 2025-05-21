import os
from supabase import create_client, Client

SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]

class SupabaseClient:
    def __init__(self):
        self.url = SUPABASE_URL
        self.key = SUPABASE_KEY
        self.client: Client = create_client(self.url, self.key)

        self.authenticate(os.environ["SUPABASE_EMAIL"], os.environ["SUPABASE_PASSWORD"])

    def authenticate(self, email: str, password: str):
        response = self.client.auth.sign_in_with_password({"email": email, "password": password})
        
        # Check if the response has an error attribute
        if hasattr(response, "error") and response.error:
            print("Authentication failed:", response.error.message)
        else:
            print("Authenticated successfully.")