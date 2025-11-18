# approve_reject_lambda.py
import boto3

TABLE_NAME = "ArnavDocApprovals"
REGION = "ap-south-1"
dynamodb = boto3.client("dynamodb", region_name=REGION)

def lambda_handler(event, context):
    try:
        doc_id = event['queryStringParameters']['docId']
        action = event['queryStringParameters']['action'].capitalize()  # Approve/Reject
    except KeyError:
        return {"statusCode": 400, "body": "Missing docId or action"}

    dynamodb.update_item(
        TableName=TABLE_NAME,
        Key={"docId": {"S": doc_id}},
        UpdateExpression="SET #s = :status",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":status": {"S": action}}
    )

    return {"statusCode": 200, "body": f"Document {doc_id} has been {action}"}
