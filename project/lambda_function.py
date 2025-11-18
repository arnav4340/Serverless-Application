import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

DYNAMO_TABLE = os.environ.get("DYNAMO_TABLE", "DocApprovals")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")

def lambda_handler(event, context):
    print("Event received:", json.dumps(event))

    table = dynamodb.Table(DYNAMO_TABLE)

    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']
        doc_id = key

        uploader_email = "arnav@example.com"
        reviewer_email = "reviewer@example.com"

        table.put_item(Item={
            "docId": doc_id,
            "status": "PENDING",
            "s3Bucket": bucket,
            "s3Key": key,
            "uploaderEmail": uploader_email,
            "createdAt": datetime.utcnow().isoformat(),
            "decidedAt": None,
            "reviewer": reviewer_email,
            "remarks": None
        })

        message = (
            f"A new document has been uploaded.\n"
            f"Doc ID: {doc_id}\n"
            f"Uploader: {uploader_email}\n"
            f"Please review it."
        )

        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="New Document Pending Approval",
            Message=message
        )

    return {"statusCode": 200, "body": "Processed successfully"}
if __name__ == "__main__":
    # Fake S3 event for testing locally
    test_event = {
        "Records": [
            {
                "s3": {
                    "bucket": {"name": "arnav-project-bucket-2025"},
                    "object": {"key": "test-doc.pdf"}
                }
            }
        ]
    }

    # Call lambda_handler manually
    result = lambda_handler(test_event, None)
    print("Result:", result)

