import boto3
import json

api_client = boto3.client("apigateway", region_name="ap-south-1")
lambda_client = boto3.client("lambda", region_name="ap-south-1")

ACCOUNT_ID = "005405548516"   # your AWS account ID
LAMBDA_NAME = "PresignLambda"

# 1. Create REST API
response = api_client.create_rest_api(
    name="FileUploadAPI",
    description="API for generating presigned S3 URLs",
    endpointConfiguration={"types": ["REGIONAL"]}
)
api_id = response["id"]
print("✅ Created API:", api_id)

# 2. Get root resource id ("/")
resources = api_client.get_resources(restApiId=api_id)
root_id = resources["items"][0]["id"]

# 3. Create resource /upload
resource = api_client.create_resource(
    restApiId=api_id,
    parentId=root_id,
    pathPart="upload"
)
upload_id = resource["id"]

# 4. Add POST method
api_client.put_method(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="POST",
    authorizationType="NONE"
)

# 5. Link POST → Lambda
lambda_arn = lambda_client.get_function(FunctionName=LAMBDA_NAME)["Configuration"]["FunctionArn"]

api_client.put_integration(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="POST",
    type="AWS_PROXY",
    integrationHttpMethod="POST",
    uri=f"arn:aws:apigateway:ap-south-1:lambda:path/2015-03-31/functions/{lambda_arn}/invocations"
)

# 6. Enable CORS (OPTIONS method)
api_client.put_method(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="OPTIONS",
    authorizationType="NONE"
)

api_client.put_integration(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="OPTIONS",
    type="MOCK",
    requestTemplates={"application/json": '{"statusCode": 200}'}
)

# Method response for OPTIONS
api_client.put_method_response(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="OPTIONS",
    statusCode="200",
    responseModels={"application/json": "Empty"},
    responseParameters={
        "method.response.header.Access-Control-Allow-Headers": True,
        "method.response.header.Access-Control-Allow-Methods": True,
        "method.response.header.Access-Control-Allow-Origin": True,
    }
)

# Integration response for OPTIONS
api_client.put_integration_response(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="OPTIONS",
    statusCode="200",
    responseTemplates={"application/json": ""},
    responseParameters={
        "method.response.header.Access-Control-Allow-Headers": "'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token'",
        "method.response.header.Access-Control-Allow-Methods": "'OPTIONS,POST'",
        "method.response.header.Access-Control-Allow-Origin": "'*'",
    }
)

# 7. Add POST method response headers for CORS
api_client.put_method_response(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="POST",
    statusCode="200",
    responseModels={"application/json": "Empty"},
    responseParameters={
        "method.response.header.Access-Control-Allow-Origin": True,
    }
)

api_client.put_integration_response(
    restApiId=api_id,
    resourceId=upload_id,
    httpMethod="POST",
    statusCode="200",
    responseTemplates={"application/json": ""},
    responseParameters={
        "method.response.header.Access-Control-Allow-Origin": "'*'"
    }
)

# 8. Deploy API
api_client.create_deployment(restApiId=api_id, stageName="dev")

# 9. Add Lambda permission for API Gateway
try:
    lambda_client.add_permission(
        FunctionName=LAMBDA_NAME,
        StatementId="APIGatewayInvoke",
        Action="lambda:InvokeFunction",
        Principal="apigateway.amazonaws.com",
        SourceArn=f"arn:aws:execute-api:ap-south-1:{ACCOUNT_ID}:{api_id}/*/POST/upload"
    )
except lambda_client.exceptions.ResourceConflictException:
    print("⚠️ Permission already exists, skipping...")

print(f"🎉 API Gateway URL: https://{api_id}.execute-api.ap-south-1.amazonaws.com/dev/upload")
