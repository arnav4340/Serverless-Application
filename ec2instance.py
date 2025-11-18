import boto3
import os
import time

# ---------- CONFIG ----------
REGION = "ap-south-1"
AMI_ID = "ami-01b6d88af12965bb6"  # Amazon Linux 2 AMI
INSTANCE_TYPE = "t2.micro"
KEY_NAME = "my-keypair"
PEM_FILE = f"{KEY_NAME}.pem"
SECURITY_GROUP_NAME = "frontend-sg"
FRONTEND_FILE = "index1.html"

ec2 = boto3.client("ec2", region_name=REGION)

# ---------- 1. CREATE / LOAD KEY PAIR ----------
print("🔹 Checking/creating key pair...")
try:
    ec2.describe_key_pairs(KeyNames=[KEY_NAME])
    print(f"ℹ️ Key pair '{KEY_NAME}' already exists, using it.")
except Exception:
    print(f"✅ Key pair '{KEY_NAME}' not found, creating new one...")
    key_pair = ec2.create_key_pair(KeyName=KEY_NAME)
    private_key = key_pair["KeyMaterial"]
    with open(PEM_FILE, "w") as f:
        f.write(private_key)
    os.chmod(PEM_FILE, 0o400)
    print(f"✅ Saved private key to {PEM_FILE}")

# ---------- 2. SECURITY GROUP ----------
print("🔹 Checking/creating security group...")
try:
    vpc_id = ec2.describe_vpcs()["Vpcs"][0]["VpcId"]
    sg = ec2.create_security_group(
        GroupName=SECURITY_GROUP_NAME,
        Description="Allow SSH and HTTP access for frontend hosting",
        VpcId=vpc_id
    )
    sg_id = sg["GroupId"]
    ec2.authorize_security_group_ingress(
        GroupId=sg_id,
        IpPermissions=[
            {"IpProtocol": "tcp", "FromPort": 22, "ToPort": 22, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]},
            {"IpProtocol": "tcp", "FromPort": 80, "ToPort": 80, "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}
        ]
    )
    print(f"✅ Security group {SECURITY_GROUP_NAME} created ({sg_id})")
except Exception:
    sg = ec2.describe_security_groups(GroupNames=[SECURITY_GROUP_NAME])
    sg_id = sg["SecurityGroups"][0]["GroupId"]
    print(f"ℹ️ Using existing SG {SECURITY_GROUP_NAME} ({sg_id})")

# ---------- 3. CHECK FOR EXISTING RUNNING INSTANCE ----------
print("🔹 Checking for existing running instance...")
instances = ec2.describe_instances(
    Filters=[
        {"Name": "instance-state-name", "Values": ["pending", "running"]},
        {"Name": "key-name", "Values": [KEY_NAME]},
        {"Name": "instance.group-id", "Values": [sg_id]}
    ]
)

if instances["Reservations"]:
    instance_info = instances["Reservations"][0]["Instances"][0]
    instance_id = instance_info["InstanceId"]
    public_dns = instance_info["PublicDnsName"]
    state = instance_info["State"]["Name"]
    print(f"ℹ️ Found existing instance {instance_id} (state: {state})")
    if state != "running":
        print("⏳ Waiting for instance to run...")
        ec2.get_waiter("instance_running").wait(InstanceIds=[instance_id])
        desc = ec2.describe_instances(InstanceIds=[instance_id])
        public_dns = desc["Reservations"][0]["Instances"][0]["PublicDnsName"]
else:
    # ---------- 4. USER DATA SCRIPT ----------
    print("🔹 Preparing user data script...")
    with open(FRONTEND_FILE, "r", encoding="utf-8") as f:
        html_content = f.read()
    user_data_script = f"""#!/bin/bash
yum update -y
yum install -y httpd
systemctl start httpd
systemctl enable httpd
sleep 10
cat > /var/www/html/index.html <<'EOF'
{html_content}
EOF
"""

    # ---------- 5. LAUNCH EC2 ----------
    print("🚀 Launching new EC2 instance...")
    instance = ec2.run_instances(
        ImageId=AMI_ID,
        InstanceType=INSTANCE_TYPE,
        KeyName=KEY_NAME,
        MinCount=1,
        MaxCount=1,
        SecurityGroupIds=[sg_id],
        UserData=user_data_script,
    )
    instance_id = instance["Instances"][0]["InstanceId"]
    print(f"⏳ Instance {instance_id} launched, waiting to run...")
    ec2.get_waiter("instance_running").wait(InstanceIds=[instance_id])
    desc = ec2.describe_instances(InstanceIds=[instance_id])
    public_dns = desc["Reservations"][0]["Instances"][0]["PublicDnsName"]

# ---------- 6. FINAL OUTPUT ----------
print(f"✅ EC2 is live! Instance ID: {instance_id}")
print(f"🌍 Access your frontend here: http://{public_dns}")
print(f"🔑 Your SSH key is saved as {PEM_FILE} (chmod 400 on Linux/Mac).")
