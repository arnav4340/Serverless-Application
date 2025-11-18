# s3processlambda.py
import boto3
import json
import os
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

TABLE_NAME = os.environ.get("TABLE_NAME")
TOPIC_ARN = os.environ.get("TOPIC_ARN")

def lambda_handler(event, context):
    table = dynamodb.Table(TABLE_NAME)
    for rec in event.get("Records", []):
        try:
            bucket = rec["s3"]["bucket"]["name"]
            key = rec["s3"]["object"]["key"]
            size = rec["s3"]["object"].get("size", 0)
            ts = datetime.utcnow().isoformat()

            # Put metadata in DynamoDB
            item = {
                "fileId": key,
                "bucket": bucket,
                "size": int(size),
                "uploadedAt": ts,
                "status": "UPLOADED"
            }
            table.put_item(Item=item)

            # Publish to SNS
            msg = f"Your file was uploaded.\n\nFile: {key}\nBucket: {bucket}\nTime(UTC): {ts}"
            sns.publish(TopicArn=TOPIC_ARN, Subject="File Uploaded to S3", Message=msg)
        except Exception as e:
            print("Error processing record:", e)
    return {"statusCode": 200, "body": json.dumps("Done")}
