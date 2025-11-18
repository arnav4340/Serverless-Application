import boto3
from botocore.exceptions import ClientError

AWS_ACCESS_KEY = 'AKIAQCQRSD7SFDTNYRGV'
AWS_SECRET_KEY = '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'
REGION = 'ap-south-1'
BUCKET_NAME = 'my-frontend-uploads-unique'

s3 = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=REGION
)

# 1. Create bucket (if not exists)
try:
    response = s3.create_bucket(
        Bucket=BUCKET_NAME,
        CreateBucketConfiguration={'LocationConstraint': REGION}
    )
    print(f'Bucket "{BUCKET_NAME}" created successfully.')
except ClientError as e:
    print(f'Error creating bucket: {e}')

# 2. Apply CORS configuration (important for frontend uploads)
cors_configuration = {
    "CORSRules": [
        {
            "AllowedHeaders": ["*"],
            "AllowedMethods": ["PUT", "POST", "GET"],
            "AllowedOrigins": ["*"],  # later restrict to ["http://127.0.0.1:5500"] or your domain
            "ExposeHeaders": ["ETag"],
            "MaxAgeSeconds": 3000
        }
    ]
}

try:
    s3.put_bucket_cors(
        Bucket=BUCKET_NAME,
        CORSConfiguration=cors_configuration
    )
    print(f'CORS configuration applied to bucket "{BUCKET_NAME}".')
except ClientError as e:
    print(f'Error applying CORS: {e}')
