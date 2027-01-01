import json

from strands import Agent, tool
from strands.models import BedrockModel

from agent_output import print_answer
from threat_data import lookup

model = BedrockModel(model_id="amazon.nova-lite-v1:0", region_name="ap-southeast-2",
                     temperature=0.0, max_tokens=800)
called = []


def specialist(name, role, facts):
    """Run one specialist on facts that the code supplies."""
    if len(called) >= 4:
        return "Call limit reached. Give your answer now."
    called.append(name)
    agent = Agent(model=model, callback_handler=None, system_prompt=role)
    result = agent(f"Give a finding in under 60 words using only these facts: {facts}")
    if result.stop_reason != "end_turn":
        return f"{name} gave an incomplete answer."
    return str(result)


@tool
def ip_specialist(ip_address: str) -> str:
    """Assess the reputation of one IP address."""
    return specialist("ip_specialist", "You are an IP reputation analyst. Data is synthetic.",
                      json.dumps(lookup(ip_address)))


@tool
def vulnerability_specialist(cve_id: str) -> str:
    """Assess one vulnerability by its CVE ID."""
    with open("vulnerability_database.json", encoding="utf-8-sig") as file:
        record = json.load(file).get(cve_id.upper(), "Not found")
    return specialist("vulnerability_specialist", "You are a vulnerability analyst. Data is synthetic.",
                      json.dumps(record))


@tool
def cloud_specialist() -> str:
    """Assess the AWS cloud configuration before remediation."""
    with open("cloud_security_data.json", encoding="utf-8-sig") as file:
        data = file.read()
    return specialist("cloud_specialist", "You are a cloud security analyst. Data is synthetic.", data)


supervisor = Agent(
    model=model,
    callback_handler=None,
    tools=[ip_specialist, vulnerability_specialist, cloud_specialist],
    system_prompt="You are a SOC supervisor. Call only the specialists the question needs, "
                  "then summarise their findings. Never report a finding from a specialist you did not call.",
)

questions = [
    "Is 198.51.100.20 dangerous?",
    "Assess CVE-2024-TEST01 and check the IP 192.0.2.10.",
    "Are there problems in our cloud configuration?",
]

for question in questions:
    called.clear()
    supervisor.messages.clear()
    print(f"\nQUESTION: {question}")
    result = supervisor(question)
    print("Specialists run (recorded by code):", ", ".join(called) or "none")
    print(str(result) if result.stop_reason == "end_turn" else "BLOCKED: " + result.stop_reason)

