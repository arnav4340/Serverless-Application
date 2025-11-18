import boto3

# Initialize client
apigateway = boto3.client("apigatewayv2", region_name="ap-south-1")
lambda_arn = "arn:aws:lambda:ap-south-1:005405548516:function:ApproveRejectHandler"

# 1️⃣ Create API
api_response = apigateway.create_api(
    Name="DocumentReviewAPI",
    ProtocolType="HTTP"
)
api_id = api_response["ApiId"]
api_url = api_response["ApiEndpoint"]

# 2️⃣ Create route
route_response = apigateway.create_route(
    ApiId=api_id,
    RouteKey="GET /review"
)
route_id = route_response["RouteId"]

# 3️⃣ Integrate Lambda
integration_response = apigateway.create_integration(
    ApiId=api_id,
    IntegrationType="AWS_PROXY",
    IntegrationUri=f"arn:aws:apigateway:ap-south-1:lambda:path/2015-03-31/functions/{lambda_arn}/invocations",
    PayloadFormatVersion="2.0"
)
integration_id = integration_response["IntegrationId"]

apigateway.update_route(
    ApiId=api_id,
    RouteId=route_id,
    Target=f"integrations/{integration_id}"
)

# 4️⃣ Deploy API
stage_response = apigateway.create_stage(
    ApiId=api_id,
    StageName="prod",
    AutoDeploy=True
)
stage_url = f"{api_url}/prod/review"
print(f"✅ API Gateway deployed at: {stage_url}")
