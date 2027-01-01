import json

with open("cloud_security_data_remediated.json", "r") as file:
    data = json.load(file)

checks = []

for resource in data["resources"]:

    if resource["resource_type"] == "S3_BUCKET":
        checks.append(("S3 public access", not resource["public_access"]))
        checks.append(("S3 encryption", resource["encryption"]))

    elif resource["resource_type"] == "SECURITY_GROUP":
        ssh_rules = [
            rule for rule in resource["inbound_rules"]
            if rule["port"] == 22
        ]
        ssh_restricted = all(
            rule["source"] != "0.0.0.0/0"
            for rule in ssh_rules
        )
        checks.append(("SSH access restriction", ssh_restricted))

    elif resource["resource_type"] == "IAM_ROLE":
        checks.append((
            "IAM least privilege",
            resource["policy"] != "AdministratorAccess"
        ))

    elif resource["resource_type"] == "CLOUDTRAIL":
        checks.append(("CloudTrail logging", resource["enabled"]))
        checks.append(("CloudTrail encryption", resource["log_encryption"]))

passed = sum(1 for _, result in checks if result)
total = len(checks)
score = round((passed / total) * 100, 2)

print("\n===== MAYA AI CLOUD SECURITY POSTURE =====\n")

for name, result in checks:
    print(f"{name}: {'PASS' if result else 'FAIL'}")

print("\nControls passed:", passed)
print("Total controls:", total)
print("Security posture score:", score, "/ 100")
print("Compliance percentage:", score, "%")
