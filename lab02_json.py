import json
import boto3

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")

system = """You triage security alerts. Reply with one JSON object only.
Keys: severity (LOW, MEDIUM, HIGH or CRITICAL), summary (string), actions (list of 3 strings).
Example alert: One failed login by a known user, then a successful one.
Example reply: {"severity": "LOW", "summary": "Likely a mistyped password.",
"actions": ["No block needed", "Keep monitoring", "Confirm MFA is on"]}"""

alert = "40 failed logins for service_account from 198.51.100.20 in five minutes."
passed = 0

for run in range(1, 6):
    r = client.converse(
        modelId="amazon.nova-micro-v1:0",
        system=[{"text": system}],
        messages=[{"role": "user", "content": [{"text": alert}]}],
        inferenceConfig={"temperature": 0.0, "maxTokens": 400},
    )
    text = r["output"]["message"]["content"][0]["text"]
    try:
        assert r["stopReason"] == "end_turn", r["stopReason"]
        data = json.loads(text)
        assert data["severity"] in ("LOW", "MEDIUM", "HIGH", "CRITICAL"), "bad severity"
        assert isinstance(data["summary"], str), "bad summary"
        assert len(data["actions"]) == 3, "need 3 actions"
        passed += 1
        print(run, "PASS", data["severity"])
    except Exception as error:
        print(run, "FAIL", type(error).__name__, error)
        print(text)

print(f"{passed} of 5 valid")
