# s3_to_lambda_hook.py
import boto3

s3 = boto3.client("s3", region_name="ap-south-1")
lambda_client = boto3.client("lambda", region_name="ap-south-1")

BUCKET = "my-frontend-uploads-unique"
LAMBDA_NAME = "S3ProcessLambda"
STATEMENT_ID = "AllowS3Invoke"  # keep this consistent

# Get Lambda ARN
lambda_arn = lambda_client.get_function(FunctionName=LAMBDA_NAME)["Configuration"]["FunctionArn"]

# 1) Remove old permission if exists
try:
    lambda_client.remove_permission(
        FunctionName=LAMBDA_NAME,
        StatementId=STATEMENT_ID
    )
    print("Old permission removed")
except Exception as e:
    print("No old permission to remove:", e)

# 2) Add fresh permission
try:
    lambda_client.add_permission(
        FunctionName=LAMBDA_NAME,
        StatementId=STATEMENT_ID,
        Action="lambda:InvokeFunction",
        Principal="s3.amazonaws.com",
        SourceArn=f"arn:aws:s3:::{BUCKET}"
    )
    print("Permission added for S3 to invoke Lambda")
except Exception as e:
    print("Error adding permission:", e)

# 3) Configure S3 notification
notif = {
    "LambdaFunctionConfigurations": [
        {
            "LambdaFunctionArn": lambda_arn,
            "Events": ["s3:ObjectCreated:*"]
        }
    ]
}

s3.put_bucket_notification_configuration(
    Bucket=BUCKET,
    NotificationConfiguration=notif
)
print("S3 notification configured.")
