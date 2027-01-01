from datetime import datetime

from agent_operations import AGENTS, run_script

def execute_specialist(name):

    print("\n" + "=" * 65)
    print("EXECUTING SPECIALIST:", name.upper())
    print("=" * 65)

    record = run_script(name)
    print(record["output"])

    if record["status"] != "SUCCESS":
        print("ERROR:", record["error"])

    return {"specialist": name, "status": record["status"]}


def main():

    print("\n===== MAYA AI MULTI-AGENT SECURITY ORCHESTRATOR =====")
    print("Started:", datetime.now().isoformat())

    results = [execute_specialist(agent_name) for agent_name in AGENTS]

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
