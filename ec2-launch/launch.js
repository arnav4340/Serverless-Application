import { EC2Client, RunInstancesCommand, DescribeSubnetsCommand } from "@aws-sdk/client-ec2";


// AWS client
const client = new EC2Client({
  region: "ap-south-1",
  credentials: {
    accessKeyId: "AKIAQCQRSD7SFDTNYRGV",
    secretAccessKey: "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",
  },
});

const getDefaultSubnetId = async () => {
  try {
    const subnetsData = await client.send(new DescribeSubnetsCommand({}));
    return subnetsData.Subnets[0].SubnetId;
  } catch (err) {
    console.error("Error fetching subnet:", err);
    return null;
  }
};

const runInstance = async () => {
  try {
    const subnetId = await getDefaultSubnetId();
    if (!subnetId) {
      console.error("No subnet available. Cannot create instance.");
      return;
    }

    const instanceParams = {
      ImageId: "ami-02d26659fd82cf299",
      InstanceType: "t2.micro",
      MinCount: 1,
      MaxCount: 1,
      KeyName: "mykeypair",
      SecurityGroupIds: ["sg-08296ac70eed8eb39"],
      SubnetId: subnetId,
    };

    const data = await client.send(new RunInstancesCommand(instanceParams));
    console.log("EC2 Instance created successfully:", data.Instances[0].InstanceId);
  } catch (err) {
    console.error("Error creating EC2 instance:", err);
  }
};

runInstance();
