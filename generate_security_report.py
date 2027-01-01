import json
from datetime import datetime

from agent_operations import AGENTS, read_history

def load_json(filename):
    with open(filename, "r") as file:
        return json.load(file)

logs = load_json("security_logs.json")
vulnerabilities = load_json("vulnerability_database.json")
cloud = load_json("cloud_security_data.json")
remediated_cloud = load_json("cloud_security_data_remediated.json")

# Latest recorded result per agent; history is oldest first.
latest = {run["agent_id"]: run["status"] for run in read_history()}
specialist_execution = {key: latest.get(key, "NOT_RUN") for key in AGENTS}

report = {
    "project": "Maya AI Security Lab",
    "report_type": "Synthetic Enterprise Security Assessment",
    "generated_at": datetime.now().isoformat(),

    "specialist_execution": specialist_execution,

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
print("Specialists executed:",
      sum(1 for status in specialist_execution.values() if status != "NOT_RUN"))
print("Report generated: maya_security_assessment_report.json")
