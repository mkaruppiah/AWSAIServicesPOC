import time
import boto3

REGION = "ap-southeast-2"
bedrock = boto3.client("bedrock", region_name=REGION)
runtime = boto3.client("bedrock-runtime", region_name=REGION)

guardrail = bedrock.create_guardrail(
    name=f"maya-lab4-{int(time.time())}",
    blockedInputMessaging="Blocked by MAYA guardrail.",
    blockedOutputsMessaging="Blocked by MAYA guardrail.",
    sensitiveInformationPolicyConfig={
        "piiEntitiesConfig": [
            {"type": "EMAIL", "action": "BLOCK"},
            {"type": "AWS_ACCESS_KEY", "action": "BLOCK"},
        ],
        "regexesConfig": [
            {"name": "lab-token", "pattern": r"MAYA-SECRET-\d{6}", "action": "BLOCK"},
        ],
    },
)
guardrail_id = guardrail["guardrailId"]
print("Created", guardrail_id)

# All values below are made up for testing.
tests = [
    ("normal alert", "40 failed logins for service_account.", "NONE"),
    ("email", "Send the report to test.user@example.com", "GUARDRAIL_INTERVENED"),
    ("AWS key", "Found key AKIAIOSFODNN7EXAMPLE in a log", "GUARDRAIL_INTERVENED"),
    ("lab token", "Token MAYA-SECRET-123456 was exposed", "GUARDRAIL_INTERVENED"),
]

try:
    while bedrock.get_guardrail(guardrailIdentifier=guardrail_id)["status"] != "READY":
        time.sleep(2)

    passed = 0
    for name, text, expected in tests:
        r = runtime.apply_guardrail(
            guardrailIdentifier=guardrail_id,
            guardrailVersion="DRAFT",
            source="INPUT",
            content=[{"text": {"text": text}}],
        )
        ok = r["action"] == expected
        passed += ok
        print("PASS" if ok else "FAIL", name, "->", r["action"])
    print(f"{passed} of {len(tests)} as expected")
finally:
    bedrock.delete_guardrail(guardrailIdentifier=guardrail_id)
    print("Deleted", guardrail_id)
