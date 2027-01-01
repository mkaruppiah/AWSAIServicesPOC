import boto3

client = boto3.client(
    "bedrock-runtime",
    region_name="ap-southeast-2"
)

response = client.converse(
    modelId="amazon.nova-micro-v1:0",
    messages=[
        {
            "role": "user",
            "content": [
                {"text": "Explain the importance of cybersecurity monitoring in an enterprise in three sentences."}
            ]
        }
    ],
    inferenceConfig={
        "maxTokens": 200,
        "temperature": 0.2
    }
)

print(response["output"]["message"]["content"])
print("Usage:", response.get("usage"))
