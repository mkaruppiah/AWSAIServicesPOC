import boto3

bedrock = boto3.client("bedrock", region_name="ap-southeast-2")

print("=== On-demand text models ===")
models = bedrock.list_foundation_models(
    byOutputModality="TEXT", byInferenceType="ON_DEMAND")
for m in models["modelSummaries"]:
    print(m["modelId"])

print("\n=== Inference profiles ===")
for p in bedrock.list_inference_profiles()["inferenceProfileSummaries"]:
    print(p["inferenceProfileId"])
