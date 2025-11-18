import boto3
from botocore.exceptions import ClientError

def create_iam_user(username):
    iam = boto3.client('iam')

    try:
        # 1. Create IAM User
        iam.create_user(UserName=username)
        print(f"✅ User '{username}' created successfully!")

        # 2. Attach Required Policies
        policies = [
            'arn:aws:iam::aws:policy/AmazonS3FullAccess',
            'arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess',
            'arn:aws:iam::aws:policy/AmazonSNSFullAccess',
            'arn:aws:iam::aws:policy/CloudWatchLogsFullAccess',
            'arn:aws:iam::aws:policy/IAMFullAccess',
            'arn:aws:iam::aws:policy/AWSLambda_FullAccess',
            'arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole'  # ✅ Added here
        ]

        for policy in policies:
            iam.attach_user_policy(UserName=username, PolicyArn=policy)
            print(f"✅ Attached policy {policy} to '{username}'")

        # 3. Create Access Key
        response = iam.create_access_key(UserName=username)
        access_key = response['AccessKey']['AccessKeyId']
        secret_key = response['AccessKey']['SecretAccessKey']

        print("✅ Access keys created:")
        print("   AWS Access Key ID:", access_key)
        print("   AWS Secret Access Key:", secret_key)
        print("⚠️ Save these keys securely (you won’t see Secret again later).")

        return access_key, secret_key

    except ClientError as e:
        print("❌ Error:", e)
        return None, None


if __name__ == "__main__":
    username = "newprogramuser2"  # change username
    create_iam_user(username)
