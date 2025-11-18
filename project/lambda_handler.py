import boto3
from botocore.exceptions import ClientError
import uuid
import os

# ---------- CONFIG ----------
TABLE_NAME = "ArnavDocApprovals"
TOPIC_NAME = "ArnavDocApprovalNotifications"
REVIEWER_EMAIL = "arnavsingh2460@gmail.com"
REGION = "ap-south-1"
API_BASE_URL = "https://your-api.com/review"  # Replace with your API endpoint
# ----------------------------

# Initialize clients
dynamodb = boto3.client("dynamodb", region_name=REGION)
sns = boto3.client("sns", region_name=REGION)

# ----------------------------
# Insert record into DynamoDB
# ----------------------------
def insert_record(doc_id, bucket, object_key):
    dynamodb.put_item(
        TableName=TABLE_NAME,
        Item={
            "docId": {"S": doc_id},
            "bucket": {"S": bucket},
            "objectKey": {"S": object_key},
            "status": {"S": "Pending"}
        }
    )
    print(f"✅ Record inserted: {doc_id}")

# ----------------------------
# Send SNS email with Approve/Reject links
# ----------------------------
def send_sns_email(doc_id, bucket, object_key):
    # Create SNS topic if not exists
    response = sns.create_topic(Name=TOPIC_NAME)
    topic_arn = response["TopicArn"]

    # Subscribe reviewer (email)
    sns.subscribe(
        TopicArn=topic_arn,
        Protocol="email",
        Endpoint=REVIEWER_EMAIL
    )

    approve_link = f"{API_BASE_URL}?docId={doc_id}&action=approve"
    reject_link = f"{API_BASE_URL}?docId={doc_id}&action=reject"

    message = f"""
A new document has been uploaded to S3:

Bucket: {bucket}
Object Key: {object_key}
Document ID: {doc_id}

Please review and take action:

✅ Approve: {approve_link}
❌ Reject: {reject_link}
"""

    sns.publish(
        TopicArn=topic_arn,
        Message=message,
        Subject="New Document Approval Request"
    )
    print("📧 SNS email sent to reviewer.")

# ----------------------------
# Lambda handler triggered by S3
# ----------------------------
def lambda_handler(event, context):
    # Extract S3 info
    try:
        bucket = event['Records'][0]['s3']['bucket']['name']
        object_key = event['Records'][0]['s3']['object']['key']
    except KeyError:
        print("❌ Event not from S3 or missing data")
        return {"statusCode": 400, "body": "Invalid event"}

    # Generate unique document ID
    doc_id = str(uuid.uuid4())

    # 1️⃣ Insert record into DynamoDB
    insert_record(doc_id, bucket, object_key)

    # 2️⃣ Send SNS email to reviewer
    send_sns_email(doc_id, bucket, object_key)

    return {"statusCode": 200, "body": f"Document {doc_id} recorded and email sent."}
if __name__ == "__main__":
    # Simulated S3 upload event
    test_event = {
        "Records": [
            {
                "s3": {
                    "bucket": {"name": "your-bucket-name"},
                    "object": {"key": "test-file.txt"}
                }
            }
        ]
    }

    # Context can be None for testing
    result = lambda_handler(test_event, None)
    print(result)

