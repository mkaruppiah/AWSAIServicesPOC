import json

with open("cloud_security_data_remediated.json", "r") as file:
    data = json.load(file)

print("\n===== CLOUD SECURITY REMEDIATION VALIDATION =====\n")

for resource in data["resources"]:
    print("Resource:", resource["name"])
    print("Type:", resource["resource_type"])
    print("Status:", resource.get("remediation_status", "NOT SET"))

    if resource["resource_type"] == "S3_BUCKET":
        print("Public access:", resource["public_access"])
        print("Encryption:", resource["encryption"])

    elif resource["resource_type"] == "SECURITY_GROUP":
        print("Inbound rules:", resource["inbound_rules"])

    elif resource["resource_type"] == "IAM_ROLE":
        print("Policy:", resource["policy"])

    elif resource["resource_type"] == "CLOUDTRAIL":
        print("Logging enabled:", resource["enabled"])
        print("Log encryption:", resource["log_encryption"])

    print("-" * 50)
