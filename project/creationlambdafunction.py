import boto3
import json

lambda_client = boto3.client('lambda')

def create_lambda_function():
    with open("lambda_package.zip", "rb") as f:
        zipped_code = f.read()

    response = lambda_client.create_function(
        FunctionName="DocIngestLambda",
        Runtime="python3.9",
        Role="arn:aws:iam::005405548516:role/LambdaS3ExecdutionRole",  # ✅ Replace with your actual IAM role ARN
        Handler="lambda_function.lambda_handler",
        Code={'ZipFile': zipped_code},
        Timeout=60,
        MemorySize=128,
        Environment={
            'Variables': {
                'DYNAMO_TABLE': 'DocApprovals',
                'SNS_TOPIC_ARN': 'arn:aws:sns:ap-south-1:005405548516:YourSNSTopic'  # ✅ Replace "YourSNSTopic" with your SNS topic name
            }
        }
    )

    print("✅ Lambda created:", response["FunctionArn"])
    return response["FunctionArn"]

if __name__ == "__main__":
    create_lambda_function()
