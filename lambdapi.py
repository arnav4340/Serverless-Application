import json
import boto3
import os

s3_client = boto3.client("s3")
BUCKET_NAME = os.environ.get("BUCKET_NAME")  # Store bucket name in Lambda env variable

def lambda_handler(event, context):
    try:
        # Extract query parameters (file name & content type)
        params = event.get("queryStringParameters", {})
        file_name = params.get("file_name")
        content_type = params.get("content_type", "application/octet-stream")

        if not file_name:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "file_name is required"})
            }

        # Generate pre-signed URL for PUT
        presigned_url = s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": file_name,
                "ContentType": content_type
            },
            ExpiresIn=3600  # 1 hour validity
        )

        return {
            "statusCode": 200,
            "headers": {"Access-Control-Allow-Origin": "*"},  # Enable CORS
            "body": json.dumps({"upload_url": presigned_url})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
