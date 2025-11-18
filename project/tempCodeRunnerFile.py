import boto3

# Initialize S3 client
s3_client = boto3.client("s3")

def add_s3_trigger(bucket_name, lambda_arn):
    try:
        # Define trigger config
        notification = {
            "LambdaFunctionConfigurations": [
                {
                    "LambdaFunctionArn": lambda_arn,
                    "Events": ["s3:ObjectCreated:*"]  # trigger on all new uploads
                }
            ]
        }

        # Attach trigger to the bucket
        s3_client.put_bucket_notification_configuration(
            Bucket=bucket_name,
            NotificationConfiguration=notification
        )

        print(f"✅ Trigger added: {bucket_name} → {lambda_arn}")

    except Exception as e:
        print(f"❌ Error adding trigger: {str(e)}")


if __name__ == "__main__":
    bucket_name = "arnav-project-bucket-2025-001"  # your bucket name
    lambda_arn = "arn:aws:lambda:ap-south-1:005405548516:function:DocIngestLambda"  # no leading space

    add_s3_trigger(bucket_name, lambda_arn)

