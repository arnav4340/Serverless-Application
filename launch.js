// import AWS SDK
import AWS from "aws-sdk";

// create EC2 client in ap-south-1 (Mumbai)
const ec2 = new AWS.EC2({ region: "ap-south-1" });

async function launchInstance() {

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
