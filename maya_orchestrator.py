import subprocess
import sys
from datetime import datetime

SPECIALISTS = {
    "security_alert": "security_agent.py",
    "ip_reputation": "ip_reputation_agent.py",
    "vulnerability": "vulnerability_agent.py",
    "log_analysis": "log_analysis_agent.py",
    "cloud_security": "cloud_security_agent.py"
}

def execute_specialist(name, script):

    print("\n" + "=" * 65)
    print("EXECUTING SPECIALIST:", name.upper())
    print("=" * 65)

    try:
        result = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            timeout=180
        )

        if result.returncode == 0:
            print(result.stdout)
            return {
                "specialist": name,
                "status": "SUCCESS",
                "output": result.stdout
            }

        print("ERROR:", result.stderr)

        return {
            "specialist": name,
            "status": "FAILED",
            "output": result.stderr
        }

    except subprocess.TimeoutExpired:
        print("Execution timed out.")

        return {
            "specialist": name,
            "status": "TIMEOUT",
            "output": "Execution exceeded 180 seconds."
        }

    except Exception as error:
        print("Execution error:", str(error))

        return {
            "specialist": name,
            "status": "FAILED",
            "output": str(error)
        }


def main():

    print("\n===== MAYA AI MULTI-AGENT SECURITY ORCHESTRATOR =====")
    print("Started:", datetime.now().isoformat())

    selected_agents = [
        "security_alert",
        "ip_reputation",
        "vulnerability",
        "log_analysis",
        "cloud_security"
    ]

    results = []

    for agent_name in selected_agents:
        script = SPECIALISTS[agent_name]
        results.append(execute_specialist(agent_name, script))

    print("\n===== EXECUTION SUMMARY =====")

    for item in results:
        print(item["specialist"], ":", item["status"])

    successful = sum(
        1 for item in results if item["status"] == "SUCCESS"
    )

    print("\nSuccessful agents:", successful)
    print("Total agents:", len(results))

    print("\n===== MAYA AI ORCHESTRATION COMPLETED =====")


if __name__ == "__main__":
    main()
