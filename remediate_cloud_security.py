import json
from copy import deepcopy

SOURCE = "cloud_security_data.json"
OUTPUT = "cloud_security_data_remediated.json"

with open(SOURCE, "r") as file:
    cloud_data = json.load(file)

remediated = deepcopy(cloud_data)

for resource in remediated["resources"]:

    if resource["resource_type"] == "S3_BUCKET":
        resource["public_access"] = False
        resource["encryption"] = True
        resource["remediation_status"] = "REMEDIATED"

    elif resource["resource_type"] == "SECURITY_GROUP":
        # Restrict SSH to a synthetic approved admin IP.
        # Retain public web ports for a hypothetical public website.
        resource["inbound_rules"] = [
            {
                "port": 22,
                "source": "203.0.113.10/32",
                "purpose": "Restricted administrative access"
            },
            {
                "port": 80,
                "source": "0.0.0.0/0",
                "purpose": "Public HTTP website"
            },
            {
                "port": 443,
                "source": "0.0.0.0/0",
                "purpose": "Public HTTPS website"
            }
        ]
        resource.pop("open_ports", None)
        resource.pop("source", None)
        resource["remediation_status"] = "REMEDIATED"

    elif resource["resource_type"] == "IAM_ROLE":
        resource["policy"] = "MayaLabReadOnlySecurityAudit"
        resource["permissions_scope"] = "Read-only security assessment"
        resource["remediation_status"] = "REMEDIATED"

    elif resource["resource_type"] == "CLOUDTRAIL":
        resource["enabled"] = True
        resource["log_encryption"] = True
        resource["remediation_status"] = "REMEDIATED"

with open(OUTPUT, "w") as file:
    json.dump(remediated, file, indent=4)

print("Synthetic cloud remediation completed.")
print("Original dataset preserved:", SOURCE)
print("Remediated dataset:", OUTPUT)
print("Resources processed:", len(remediated["resources"]))
