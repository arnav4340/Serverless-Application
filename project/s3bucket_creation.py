import boto3
from botocore.exceptions import ClientError

def create_s3_bucket(bucket_name, region="ap-south-1"):
    try:
        s3 = boto3.client("s3", region_name=region)

        # Create bucket
        if region == "us-east-1":
            response = s3.create_bucket(Bucket=bucket_name)
        else:
            response = s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={"LocationConstraint": region}
            )

        print(f"✅ Bucket '{bucket_name}' created successfully in {region}")
        return True
    except ClientError as e:
        print("❌ Error while creating bucket:", e)
        return False


def upload_file_to_s3(bucket_name, file_path, object_name=None):
    """Uploads a file to S3 bucket"""
    try:
        s3 = boto3.client("s3")

        if object_name is None:
            object_name = file_path.split("/")[-1]  # take file name only

        s3.upload_file(file_path, bucket_name, object_name)
        print(f"✅ File '{file_path}' uploaded to bucket '{bucket_name}' as '{object_name}'")
        return True
    except ClientError as e:
        print("❌ Error while uploading file:", e)
        return False


if __name__ == "__main__":
    bucket_name = "arnav-project-bucket-2025-001"  # 🔹 must be unique
    region = "ap-south-1"

    # Step 1: Create bucket
    if create_s3_bucket(bucket_name, region):
        # Step 2: Upload a file (give full path of any file on your system)
        file_path = r"C:\Users\DELL\OneDrive\Pictures\Screenshots\MUssorie&kannatal3.png" # change this to your file
        upload_file_to_s3(bucket_name, file_path)
