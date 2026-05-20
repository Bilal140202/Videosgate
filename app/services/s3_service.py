import boto3
from app.core import config
from botocore.exceptions import NoCredentialsError

class S3Service:
    def __init__(self):
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=config.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
                region_name=config.AWS_REGION,
                endpoint_url=config.S3_ENDPOINT_URL
            )
        except Exception as e:
            print(f"S3 Client Initialization Error: {e}")
            self.s3_client = None
        self.bucket_name = config.S3_BUCKET_NAME

    def upload_file(self, local_path, object_name):
        if not self.s3_client:
            return False
        try:
            self.s3_client.upload_file(local_path, self.bucket_name, object_name)
            return True
        except Exception as e:
            print(f"S3 Upload Error: {e}")
            return False

    def generate_presigned_url(self, object_name, expiration=86400):
        if not self.s3_client:
            return None
        try:
            response = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': object_name},
                ExpiresIn=expiration
            )
            return response
        except Exception as e:
            print(f"S3 Presigned URL Error: {e}")
            return None
