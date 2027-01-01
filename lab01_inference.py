import boto3
from difflib import SequenceMatcher

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")
prompt = ("List five checks for repeated failed logins on a test server. "
          "One line each, under 150 words in total.")

for temperature in (0.0, 1.0):
    answers = []
    for run in (1, 2):
        r = client.converse(
            modelId="amazon.nova-micro-v1:0",
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"temperature": temperature, "maxTokens": 600},
        )
        answers.append(r["output"]["message"]["content"][0]["text"])
        print(f"temperature={temperature} run {run}: "
              f"{r['stopReason']}, out={r['usage']['outputTokens']}")

    similarity = SequenceMatcher(None, answers[0], answers[1], autojunk=False).ratio()
    print(f"Similarity between the two runs: {similarity:.0%}\n")
