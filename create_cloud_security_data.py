import json

cloud_assets = {
    "account_type": "SYNTHETIC AWS TEST ACCOUNT",
    "resources": [
        {
            "resource_id": "S3-TEST-001",
            "resource_type": "S3_BUCKET",
            "name": "mrdj-public-test-bucket",
            "public_access": True,
            "encryption": False
        },
        {
            "resource_id": "SG-TEST-001",
            "resource_type": "SECURITY_GROUP",
            "name": "test-web-security-group",
            "open_ports": [22, 80, 443],
            "source": "0.0.0.0/0"
        },
        {
            "resource_id": "IAM-TEST-001",
            "resource_type": "IAM_ROLE",
            "name": "test-admin-role",
            "policy": "AdministratorAccess"
        },
        {
            "resource_id": "CT-TEST-001",
            "resource_type": "CLOUDTRAIL",
            "name": "test-cloudtrail",
            "enabled": False
        }
    ]
}

with open("cloud_security_data.json", "w") as file:
    json.dump(cloud_assets, file, indent=4)

print("Synthetic cloud security dataset created successfully.")
print("Total resources:", len(cloud_assets["resources"]))
