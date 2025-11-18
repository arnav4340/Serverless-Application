# deploy_s3_lambda.py
import boto3, zipfile, time, os

lambda_client = boto3.client("lambda", region_name="ap-south-1")
ROLE_ARN = "arn:aws:iam::005405548516:role/LambdaS3DynamoSNSRole"  # from step 2

# zip the handler
zname = "s3processlambda.zip"
with zipfile.ZipFile(zname, "w") as z:
    z.write("s3processlambda.py")

with open(zname, "rb") as f:
    code_bytes = f.read()

# 1. Create Lambda function
resp = lambda_client.create_function(
    FunctionName="S3ProcessLambda",
    Runtime="python3.12",
    Role=ROLE_ARN,
    Handler="s3processlambda.lambda_handler",
    Code={"ZipFile": code_bytes},
    Timeout=30,
    MemorySize=128,
    Publish=True,
)
print("Created Lambda:", resp["FunctionArn"])

# 2. Wait until Lambda is active
print("Waiting for Lambda to become Active...")
waiter = lambda_client.get_waiter("function_active")
waiter.wait(FunctionName="S3ProcessLambda")
print("Lambda is Active ✅")

# 3. Update environment variables
lambda_client.update_function_configuration(
    FunctionName="S3ProcessLambda",
    Environment={
        "Variables": {
            "TABLE_NAME": "fileuploadtables",
            "TOPIC_ARN": "arn:aws:sns:ap-south-1:005405548516:FileUploadTopic"
        }
    }
)
print("Environment variables set ✅")

print("Lambda deployment done 🎉")
