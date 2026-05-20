import os
from dotenv import load_dotenv

load_dotenv()

TEMP_DIR = os.getenv("TEMP_DIR", "/tmp/shorts_maker")
SHARED_DIR = "/home/team/shared/artifacts"

# S3 Configuration
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL") # For LocalStack support

os.makedirs(TEMP_DIR, exist_ok=True)
# Only try to create SHARED_DIR if the parent exists (usually in the sandbox)
if os.path.exists("/home/team/shared"):
    os.makedirs(SHARED_DIR, exist_ok=True)
