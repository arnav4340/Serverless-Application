import boto3

lambda_client = boto3.client("lambda", region_name="ap-south-1")

lambda_client.add_permission(
    FunctionName="ApproveRejectHandler",
    StatementId="APIGatewayInvoke",  # unique name
    Action="lambda:InvokeFunction",
    Principal="apigateway.amazonaws.com"
)

print("✅ API Gateway can now call Lambda")
