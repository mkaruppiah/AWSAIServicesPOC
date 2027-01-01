import json
import sys
from agent_output import print_answer
from strands import Agent, tool
from strands.models import BedrockModel

with open("security_logs.json", "r") as file:
    security_logs = json.load(file)


@tool
def retrieve_security_logs() -> list:
    """Retrieve synthetic authentication telemetry records."""
    return security_logs


model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.1,
    max_tokens=600
)

agent = Agent(
    model=model,
    callback_handler=None,
    tools=[retrieve_security_logs],
    system_prompt="""
You are an enterprise authentication telemetry analyst.

Review the supplied synthetic records.
Summarise numerical observations and operational risk.
Clearly distinguish observations from assumptions.
Do not invent information.
Keep the response below 200 words.
"""
)

try:
    result = agent(
        "Retrieve the authentication telemetry records. "
        "Summarise failed login counts by account, source IP, "
        "successful login activity and recommended account protection measures."
    )

    print_answer("MAYA AI SECURITY LOG ANALYST", result)

except Exception as error:
    print("\nAGENT EXECUTION ERROR:")
    print(type(error).__name__)
    print(str(error))
    sys.exit(1)
