import boto3

lambda_client = boto3.client("lambda", region_name="ap-south-1")
role_arn = "arn:aws:iam::005405548516:role/LambdaApproveRejectrole"  # Must have DynamoDB permissions

response = lambda_client.create_function(
    FunctionName="ApproveRejectHandler",
    Runtime="python3.10",
    Role=role_arn,
    Handler="approve_reject_lambda.lambda_handler",
    Code={'ZipFile': open('approve_reject_lambda.zip','rb').read()},
    Timeout=30,
)

lambda_arn = response['FunctionArn']
print(f"✅ Lambda created: {lambda_arn}")
