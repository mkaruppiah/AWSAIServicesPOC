import boto3
from botocore.exceptions import ClientError

REGION = "ap-southeast-2"
MODEL_ID = "amazon.nova-micro-v1:0"

client = boto3.client(
    "bedrock-runtime",
    region_name=REGION
)

prompt = """
You are an Enterprise AI Security Analyst.

Analyse this synthetic security alert:

Alert ID: SOC-001
Source IP: 192.0.2.10
Destination: Internal application server
Event: Multiple failed authentication attempts
Severity: Medium

Provide:
1. Security assessment
2. Possible attack technique
3. Root cause hypotheses
4. Recommended detection controls
5. Recommended mitigation
6. Investigation steps

Clearly distinguish confirmed facts from hypotheses.
"""

try:
    response = client.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        inferenceConfig={
            "maxTokens": 700,
            "temperature": 0.2
        }
    )

    answer = response["output"]["message"]["content"][0]["text"]

    print("\n===== MAYA AI SECURITY ANALYST =====\n")
    print(answer)

    print("\n===== TOKEN USAGE =====")
    print(response.get("usage", {}))

except ClientError as error:
    print("AWS BEDROCK ERROR:")
    print(error.response["Error"]["Code"])
    print(error.response["Error"]["Message"])
