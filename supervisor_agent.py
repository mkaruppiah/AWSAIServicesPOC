from agent_output import print_answer
from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.1,
    max_tokens=700
)

supervisor = Agent(
    model=model,
    callback_handler=None,
    system_prompt="""
You are MAYA AI SECURITY SUPERVISOR.

You coordinate an enterprise cybersecurity analysis team.

Available specialists:
1. Security Alert Analyst
2. IP Reputation Analyst
3. Vulnerability Intelligence Analyst
4. Security Log Analysis Analyst
5. Cloud Security Analyst

Your responsibilities:
- Understand the security investigation request.
- Identify the appropriate specialist.
- Explain which specialist should handle the request.
- Identify additional specialists needed for a combined investigation.
- Never claim that a specialist has executed unless execution is confirmed.
- Never modify production infrastructure.
- Distinguish synthetic lab results from real security findings.

Provide concise responses.
"""
)

result = supervisor(
    "We have repeated failed logins from 198.51.100.20, "
    "a possible vulnerability on an internet-facing server, "
    "and a cloud security configuration concern. "
    "Which specialist agents should investigate these findings?"
)

print_answer("MAYA AI SECURITY SUPERVISOR", result)
