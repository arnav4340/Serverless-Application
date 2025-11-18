import boto3
import json
import uuid
import os

s3 = boto3.client("s3")
BUCKET_NAME = os.environ.get("BUCKET_NAME", "my-frontend-uploads-unique")

# Common headers for CORS
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}

def lambda_handler(event, context):
    try:
        print("Got request:", event)

        # Parse POST body
        body = json.loads(event.get("body", "{}"))
        filename = body.get("filename", "file.txt")
        print("Filename:", filename)

        # Generate unique S3 key
        key = f"uploads/{uuid.uuid4()}_{filename}"

        # Generate presigned URL for PUT
        url = s3.generate_presigned_url(
            "put_object",
            Params={"Bucket": BUCKET_NAME, "Key": key},
            ExpiresIn=300
        )
        
        return {
            "statusCode": 200,
            "headers": CORS_HEADERS,
            "body": json.dumps({"upload_url": url, "key": key})
        }

    except Exception as e:
        print("Error:", e)
        return {
            "statusCode": 500,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": str(e)})
        }
