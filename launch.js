// import AWS SDK
import AWS from "aws-sdk";

// create EC2 client in ap-south-1 (Mumbai)
const ec2 = new AWS.EC2({ region: "ap-south-1" });

async function launchInstance() {
  const params = {
    ImageId: "ami-02d26659fd82cf299",   // Ubuntu 22.04 LTS in ap-south-1
    InstanceType: "t2.micro",           // free tier eligible
    MinCount: 1,                        // at least 1 instance
    MaxCount: 1,                        // at most 1 instance
    KeyName: "mykeypair",              // 🔑 replace with your key pair name
    SecurityGroupIds: ["sg-08296ac70eed8eb39"], // 🔒 replace with your SG ID
  };

  try {
    const result = await ec2.runInstances(params).promise();
    const instanceId = result.Instances[0].InstanceId;

    console.log("✅ EC2 Instance Started:", instanceId);

    // Tagging (optional)
    await ec2.createTags({
      Resources: [instanceId],
      Tags: [{ Key: "Name", Value: "MyFrontendServer" }],
    }).promise();

    console.log("🏷️ Instance tagged as MyFrontendServer");
  } catch (err) {
    console.error("❌ Failed to launch instance:", err);
  }
}

launchInstance();
