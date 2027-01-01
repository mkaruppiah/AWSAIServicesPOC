import json, re, time, uuid
import boto3

REGION = "ap-southeast-2"
IMAGE = "712309505854.dkr.ecr.ap-southeast-2.amazonaws.com/randomcutforest:1"
NAME = "maya-lab13-" + uuid.uuid4().hex[:8]  # job, model, bucket and role name
BOX = {"InstanceType": "ml.m5.large", "InstanceCount": 1}

s3 = boto3.client("s3", region_name=REGION)
iam = boto3.client("iam")
sm = boto3.client("sagemaker", region_name=REGION)

with open("lab13_state.json", "x") as file:  # "x": never overwrite an earlier run
    json.dump({"name": NAME}, file)
print("Name:", NAME)

s3.create_bucket(Bucket=NAME, CreateBucketConfiguration={"LocationConstraint": REGION})
s3.put_public_access_block(Bucket=NAME, PublicAccessBlockConfiguration=dict.fromkeys(
    ["BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets"], True))
s3.upload_file("login_train.csv", NAME, "train/login_train.csv")
s3.upload_file("login_test.csv", NAME, "test/login_test.csv")
print("Private bucket created, data uploaded")

trust = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow",
         "Principal": {"Service": "sagemaker.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
access = {"Version": "2012-10-17", "Statement": [
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject", "s3:ListBucket"],
     "Resource": [f"arn:aws:s3:::{NAME}", f"arn:aws:s3:::{NAME}/*"]},
    {"Effect": "Allow", "Resource": "*", "Action": [
        "ecr:GetAuthorizationToken", "ecr:BatchCheckLayerAvailability", "ecr:GetDownloadUrlForLayer",
        "ecr:BatchGetImage", "cloudwatch:PutMetricData", "logs:CreateLogGroup",
        "logs:CreateLogStream", "logs:DescribeLogStreams", "logs:PutLogEvents"]}]}
role = iam.create_role(RoleName=NAME, AssumeRolePolicyDocument=json.dumps(trust))["Role"]["Arn"]
iam.put_role_policy(RoleName=NAME, PolicyName="lab13", PolicyDocument=json.dumps(access))
print("Role created, waiting 20 seconds for it to become usable")
time.sleep(20)

def wait(describe, key, **args):
    while True:
        info = describe(**args)
        print(" ", info[key])
        if info[key] in ("Completed", "Failed", "Stopped"):
            if info[key] != "Completed":
                raise SystemExit("Job did not complete: " + info.get("FailureReason", "no reason given"))
            return info
        time.sleep(30)

sm.create_training_job(
    TrainingJobName=NAME,
    AlgorithmSpecification={"TrainingImage": IMAGE, "TrainingInputMode": "File"},
    RoleArn=role,
    HyperParameters={"feature_dim": "4", "num_trees": "50", "num_samples_per_tree": "256"},
    InputDataConfig=[{"ChannelName": "train", "ContentType": "text/csv;label_size=0",
        "DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": f"s3://{NAME}/train/",
                                        "S3DataDistributionType": "ShardedByS3Key"}}}],
    OutputDataConfig={"S3OutputPath": f"s3://{NAME}/model/"},
    ResourceConfig={**BOX, "VolumeSizeInGB": 5},
    StoppingCondition={"MaxRuntimeInSeconds": 600})
print("Training")
done = wait(sm.describe_training_job, "TrainingJobStatus", TrainingJobName=NAME)
print("Billable training seconds:", done.get("BillableTimeInSeconds"))

sm.create_model(ModelName=NAME, ExecutionRoleArn=role, PrimaryContainer={
    "Image": IMAGE, "ModelDataUrl": done["ModelArtifacts"]["S3ModelArtifacts"]})
sm.create_transform_job(
    TransformJobName=NAME, ModelName=NAME,
    TransformInput={"DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": f"s3://{NAME}/test/"}},
                    "ContentType": "text/csv;label_size=0", "SplitType": "Line"},
    TransformOutput={"S3OutputPath": f"s3://{NAME}/scores/", "Accept": "application/jsonlines",
                     "AssembleWith": "Line"},
    TransformResources=BOX)
print("Scoring")
wait(sm.describe_transform_job, "TransformJobStatus", TransformJobName=NAME)

output = s3.get_object(Bucket=NAME, Key="scores/login_test.csv.out")["Body"].read().decode()
scores = [float(x) for x in re.findall(r'"score":\s*([0-9.eE+-]+)', output)]
rows = open("login_test.csv").read().split()
print("\nscore   hour,failed,new_device,km   (most unusual first)")
for score, row in sorted(zip(scores, rows), reverse=True):
    print(f"{score:.3f}   {row}")
print("\nNow run: python lab13_cleanup.py")
