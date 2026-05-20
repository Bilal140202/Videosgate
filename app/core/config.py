import os
from dotenv import load_dotenv

load_dotenv()

TEMP_DIR = os.getenv("TEMP_DIR", "/tmp/shorts_maker")
SHARED_DIR = "/home/team/shared/artifacts"
FALLBACK_OUTPUT_DIR = "/home/team/shared/outputs"

# S3 Configuration
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL") # For LocalStack support

# NVIDIA NIM Configuration
NVIDIA_NIM_API_KEY = os.getenv("NVIDIA_NIM_API_KEY")
NVIDIA_NIM_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_NIM_MODEL = os.getenv("NVIDIA_NIM_MODEL", "meta/llama-3.1-405b-instruct")

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
SUPABASE_BUCKET_NAME = os.getenv("SUPABASE_BUCKET_NAME", "shorts-maker")

os.makedirs(TEMP_DIR, exist_ok=True)
# Only try to create SHARED_DIR if the parent exists (usually in the sandbox)
if os.path.exists("/home/team/shared"):
    os.makedirs(SHARED_DIR, exist_ok=True)
    os.makedirs(FALLBACK_OUTPUT_DIR, exist_ok=True)
