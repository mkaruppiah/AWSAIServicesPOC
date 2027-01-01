import sys
from agent_output import print_answer
from strands import Agent
from strands.models import BedrockModel

model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.2,
    max_tokens=1200
)

agent = Agent(
    model=model,
    callback_handler=None,
    system_prompt="""
You are Maya AI Security Analyst.

Analyse enterprise security alerts using defensive cybersecurity practices.

Rules:
- Separate confirmed facts from hypotheses.
- Do not invent evidence.
- Provide practical investigation steps.
- Keep recommendations concise.
- Never perform destructive actions.
"""
)

question = """
Analyse synthetic alert SOC-001:

Source: Internal test workstation
Target: Test application
Event: Repeated unsuccessful login attempts
Severity: Medium

Provide:
1. Initial assessment
2. Three possible explanations
3. Five evidence collection steps
4. Five recommended security controls
5. Incident escalation criteria

Limit the response to approximately 600 words.
"""

try:
    result = agent(question)

    print_answer("MAYA AI SECURITY ANALYST", result)

except Exception as error:
    print("\nAGENT EXECUTION ERROR:")
    print(type(error).__name__)
    print(str(error))
    sys.exit(1)
