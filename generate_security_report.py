import json
from datetime import datetime

def load_json(filename):
    with open(filename, "r") as file:
        return json.load(file)

logs = load_json("security_logs.json")
vulnerabilities = load_json("vulnerability_database.json")
cloud = load_json("cloud_security_data.json")
remediated_cloud = load_json("cloud_security_data_remediated.json")

report = {
    "project": "Maya AI Security Lab",
    "report_type": "Synthetic Enterprise Security Assessment",
    "generated_at": datetime.now().isoformat(),

    "specialist_execution": {
        "security_alert": "SUCCESS",
        "ip_reputation": "SUCCESS",
        "vulnerability": "SUCCESS",
        "log_analysis": "SUCCESS",
        "cloud_security": "SUCCESS"
    },

    "authentication_findings": {
        "failed_login_attempts": sum(
            item["count"] for item in logs
            if item["event_type"] == "FAILED_LOGIN"
        ),
        "successful_login_attempts": sum(
            item["count"] for item in logs
            if item["event_type"] == "SUCCESSFUL_LOGIN"
        )
    },

    "vulnerability_records": vulnerabilities,

    "cloud_security_before": cloud,
    "cloud_security_after": remediated_cloud,

    "data_classification": "SYNTHETIC LAB DATA ONLY",
    "production_changes": False
}

with open("maya_security_assessment_report.json", "w") as file:
    json.dump(report, file, indent=4)

print("\n===== MAYA AI CONSOLIDATED SECURITY REPORT =====")
print("Project:", report["project"])
print("Failed login attempts:",
      report["authentication_findings"]["failed_login_attempts"])
print("Successful login attempts:",
      report["authentication_findings"]["successful_login_attempts"])
print("Specialists executed:", len(report["specialist_execution"]))
print("Report generated: maya_security_assessment_report.json")
