import boto3

def allow_s3_invoke(lambda_name, bucket_arn):
    # Initialize Lambda client
    lambda_client = boto3.client("lambda")

    try:
        # Grant permission to S3 bucket to invoke Lambda
        response = lambda_client.add_permission(
            FunctionName=lambda_name,
            StatementId="S3InvokeLambda",  # must be unique per function
            Action="lambda:InvokeFunction",
            Principal="s3.amazonaws.com",
            SourceArn=bucket_arn
        )
        print("✅ Permission granted for S3 to invoke Lambda")
        return response

    except Exception as e:
        print("❌ Error while adding permission:", str(e))
        return None


if __name__ == "__main__":
    # Example usage
    lambda_name = "DocIngestLambda"   # replace with your Lambda function name
    bucket_arn = "arn:aws:s3:::arnav-project-bucket-2025-001"  # replace with your bucket ARN

    allow_s3_invoke(lambda_name, bucket_arn)
