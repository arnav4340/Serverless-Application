# create_lambda_role.py
import boto3, json, time

iam = boto3.client("iam", region_name="ap-south-1")
ROLE_NAME = "LambdaS3DynamoSNSRole"
ACCOUNT_ID = "005405548516"   # <-- replace
assume_policy = {
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "lambda.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}

role = iam.create_role(RoleName=ROLE_NAME, AssumeRolePolicyDocument=json.dumps(assume_policy))
print("Created role:", role["Role"]["Arn"])

# Inline (least-privilege) policy
policy = {
  "Version":"2012-10-17",
  "Statement":[
    {
      "Effect":"Allow",
      "Action":[
        "logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"
      ],
      "Resource":"arn:aws:logs:*:*:*"
    },
    {
      "Effect":"Allow",
      "Action":[ "dynamodb:PutItem" ],
      "Resource":[ f"arn:aws:dynamodb:ap-south-1:{ACCOUNT_ID}:table/fileuploadtables" ]
    },
    {
      "Effect":"Allow",
      "Action":[ "sns:Publish" ],
      "Resource":[ f"arn:aws:sns:ap-south-1:{ACCOUNT_ID}:FileUploadTopic" ]
    },
    {
      "Effect":"Allow",
      "Action":[ "s3:GetObject" ],
      "Resource":[ f"arn:aws:s3:::my-frontend-uploads-unique/*" ]
    }
  ]
}

# attach inline policy
iam.put_role_policy(RoleName=ROLE_NAME, PolicyName="LambdaS3DynamoSNSPolicy", PolicyDocument=json.dumps(policy))
print("Attached inline policy")

# Wait briefly for role propagation before creating lambda
time.sleep(10)
print("Role ready.")
