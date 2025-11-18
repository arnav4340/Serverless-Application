# create_sns.py
import boto3

sns = boto3.client("sns", region_name="ap-south-1")
TOPIC_NAME = "FileUploadTopic"
EMAIL = "arnavsingh2460@gmail.com"

resp = sns.create_topic(Name=TOPIC_NAME)
topic_arn = resp["TopicArn"]
print("Topic ARN:", topic_arn)

sub = sns.subscribe(TopicArn=topic_arn, Protocol="email", Endpoint=EMAIL)
print("Subscription ARN (pending until email confirmed):", sub["SubscriptionArn"])
print(" -> Check your inbox and click Confirm Subscription.")
