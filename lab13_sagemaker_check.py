import boto3

client = boto3.client("sagemaker", region_name="ap-southeast-2")
try:
    print("Endpoints:", len(client.list_endpoints()["Endpoints"]))
    print("Training jobs:", len(client.list_training_jobs()["TrainingJobSummaries"]))
    print("SageMaker read access works.")
except Exception as error:
    print(type(error).__name__, str(error)[:200])
