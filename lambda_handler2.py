import boto3, zipfile

lambda_client = boto3.client("lambda", region_name="ap-south-1")

ROLE_ARN = "arn:aws:iam::005405548516:role/LambdaApproveRejectrole"  # replace with your IAM role ARN

# make zip file
with zipfile.ZipFile("function.zip", "w") as z:
    z.write("presignlambda.py")

# create function
with open("function.zip", "rb") as f:
    response = lambda_client.create_function(
        FunctionName="PresignLambda",
        Runtime="python3.12",
        Role=ROLE_ARN,
        Handler="presignlambda.lambda_handler",
        Code={"ZipFile": f.read()},
    )

print("Lambda created:", response["FunctionArn"])