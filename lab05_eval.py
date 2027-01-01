import json
import time
import boto3

client = boto3.client("bedrock-runtime", region_name="ap-southeast-2")
LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

system = """You triage security alerts. Reply with only JSON: {"severity": "..."}
LOW = expected or harmless activity.
MEDIUM = suspicious, needs checking, no sign of compromise.
HIGH = active attack or serious exposure.
CRITICAL = confirmed compromise or data loss."""

alerts = [
    ("One failed login by a known user, then a successful one.", "LOW"),
    ("Scheduled vulnerability scan ran from the approved scanner.", "LOW"),
    ("User logged in from their usual office IP during work hours.", "LOW"),
    ("A user logged in at 3 a.m. for the first time, with MFA passed.", "MEDIUM"),
    ("A new IAM user was created with no change ticket.", "MEDIUM"),
    ("40 failed logins for a service account from one IP in five minutes.", "HIGH"),
    ("An S3 bucket holding customer records is publicly readable.", "HIGH"),
    ("A security group now allows SSH from 0.0.0.0/0 on a production server.", "HIGH"),
    ("Admin keys used from an unknown country, then CloudTrail was disabled.", "CRITICAL"),
    ("Ransom note found and database files are encrypted.", "CRITICAL"),
]

for model in ["amazon.nova-micro-v1:0", "amazon.nova-lite-v1:0"]:
    print(f"\n=== {model} ===")
    correct = missed = alarms = invalid = tokens = 0
    seconds = 0.0
    for number, (alert, expected) in enumerate(alerts, 1):
        start = time.perf_counter()
        try:
            r = client.converse(
                modelId=model,
                system=[{"text": system}],
                messages=[{"role": "user", "content": [{"text": alert}]}],
                inferenceConfig={"temperature": 0.0, "maxTokens": 100},
            )
            seconds += time.perf_counter() - start
            tokens += r["usage"]["totalTokens"]
            assert r["stopReason"] == "end_turn", r["stopReason"]
            text = r["output"]["message"]["content"][0]["text"]
            got = json.loads(text[text.find("{"):text.rfind("}") + 1])["severity"]
            assert got in LEVELS, got
        except Exception as error:
            invalid += 1
            print(number, "INVALID", type(error).__name__, error)
            continue
        if got == expected:
            correct += 1
        else:
            print(number, "expected", expected, "got", got)
            if expected in ("HIGH", "CRITICAL") and LEVELS.index(got) < 2:
                missed += 1
            if expected in ("LOW", "MEDIUM") and LEVELS.index(got) >= 2:
                alarms += 1
    print(f"Correct {correct}/10 | Missed serious {missed} | False alarms {alarms} | Invalid {invalid}")
    print(f"Total time {seconds:.1f}s | Total tokens {tokens}")
