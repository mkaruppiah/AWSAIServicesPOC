import json

import posture

with open("cloud_security_data_remediated.json", "r") as file:
    checks = posture.evaluate(json.load(file))

summary = posture.summarise(checks)

print("\n===== MAYA AI CLOUD SECURITY POSTURE =====\n")

for check in checks:
    print(f"{check['control']}: {'PASS' if check['passed'] else 'FAIL'}")

print("\nControls passed:", summary["passed"])
print("Total controls:", summary["total"])
print("Security posture score:", summary["score"], "/ 100")
print("Compliance percentage:", summary["score"], "%")
