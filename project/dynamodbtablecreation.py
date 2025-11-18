import boto3
from botocore.exceptions import ClientError
import time

# ---------- CONFIG ----------
TABLE_NAME = "ArnavDocApprovals"
TOPIC_NAME = "ArnavDocApprovalNotifications"
REVIEWER_EMAIL = "arnavsingh2460@gmail.com"   # <-- change to your reviewer email
REGION = "ap-south-1"  # or your chosen AWS region
# ----------------------------

# Initialize clients
dynamodb = boto3.client("dynamodb", region_name=REGION)

def create_dynamodb_table():
    try:
        response = dynamodb.create_table(
            TableName=TABLE_NAME,
            KeySchema=[
                {"AttributeName": "docId", "KeyType": "HASH"}  # Partition key
            ],
            AttributeDefinitions=[
                {"AttributeName": "docId", "AttributeType": "S"}
            ],
            ProvisionedThroughput={   # Free-tier friendly
                "ReadCapacityUnits": 5,
                "WriteCapacityUnits": 5
            }
        )
        print(f"✅ Creating DynamoDB table '{TABLE_NAME}'...")

        # Wait until the table exists
        waiter = dynamodb.get_waiter('table_exists')
        waiter.wait(TableName=TABLE_NAME)
        print(f"🎉 DynamoDB table '{TABLE_NAME}' is ready.")

    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print(f"⚠️ Table '{TABLE_NAME}' already exists.")
        else:
            raise
if __name__ == "__main__":
    create_dynamodb_table()
    print("✅ Setup complete. DynamoDB table")
