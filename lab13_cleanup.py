import json, os
import boto3

REGION = "ap-southeast-2"
NAME = json.load(open("lab13_state.json"))["name"]
s3 = boto3.resource("s3", region_name=REGION)
iam = boto3.client("iam")
sm = boto3.client("sagemaker", region_name=REGION)
logs = boto3.client("logs", region_name=REGION)
failed = []

def attempt(label, action):
    try:
        action()
        print("removed:", label)
    except Exception as error:
        text = str(error)
        if any(s in text for s in ("NoSuch", "Could not find", "not found", "ResourceNotFound",
                                   "not in progress", "current status", "Completed")):
            print("nothing to remove:", label)
        else:
            failed.append(label)
            print("FAILED:", label, "-", text[:150])

def empty_bucket():
    bucket = s3.Bucket(NAME)
    bucket.objects.all().delete()
    bucket.delete()

def delete_role():
    iam.delete_role_policy(RoleName=NAME, PolicyName="lab13")
    iam.delete_role(RoleName=NAME)

def delete_logs(group):
    for s in logs.describe_log_streams(logGroupName=group, logStreamNamePrefix=NAME)["logStreams"]:
        logs.delete_log_stream(logGroupName=group, logStreamName=s["logStreamName"])

attempt("running training job", lambda: sm.stop_training_job(TrainingJobName=NAME))
attempt("running scoring job", lambda: sm.stop_transform_job(TransformJobName=NAME))
attempt("model", lambda: sm.delete_model(ModelName=NAME))
attempt("bucket and files", empty_bucket)
attempt("role", delete_role)
attempt("training logs", lambda: delete_logs("/aws/sagemaker/TrainingJobs"))
attempt("scoring logs", lambda: delete_logs("/aws/sagemaker/TransformJobs"))

if failed:
    print("\nNot everything was removed. Send me this output.")
else:
    os.remove("lab13_state.json")
    print("\nCleanup complete.")
