import os
from supabase import create_client, Client
from app.core import config

class SupabaseStorage:
    def __init__(self):
        self.url: str = config.SUPABASE_URL
        self.key: str = config.SUPABASE_SERVICE_ROLE_KEY
        self.bucket_name: str = config.SUPABASE_BUCKET_NAME
        
        if self.url and self.key:
            self.supabase: Client = create_client(self.url, self.key)
        else:
            self.supabase = None

    def upload_file(self, local_path: str, remote_path: str) -> bool:
        if not self.supabase:
            return False
        
        try:
            with open(local_path, 'rb') as f:
                self.supabase.storage.from_(self.bucket_name).upload(
                    path=remote_path,
                    file=f,
                    file_options={"cache-control": "3600", "upsert": "true"}
                )
            return True
        except Exception as e:
            print(f"Supabase Upload Error: {e}")
            return False

    def generate_signed_url(self, remote_path: str, expires_in: int = 86400) -> str:
        if not self.supabase:
            return None
        
        try:
            # create_signed_url returns a dict with 'signedURL' (older versions) or just the URL string
            res = self.supabase.storage.from_(self.bucket_name).create_signed_url(
                path=remote_path,
                expires_in=expires_in
            )
            if isinstance(res, dict) and 'signedURL' in res:
                return res['signedURL']
            return res
        except Exception as e:
            print(f"Supabase Signed URL Error: {e}")
            return None
