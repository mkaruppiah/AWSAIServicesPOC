import json
import sys
from agent_output import print_answer
from strands import Agent, tool
from strands.models import BedrockModel

with open("cloud_security_data.json", "r") as file:
    cloud_data = json.load(file)


@tool
def inspect_cloud_resources() -> dict:
    """Retrieve synthetic AWS cloud security configuration records."""
    return cloud_data


model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.1,
    max_tokens=1200
)

agent = Agent(
    model=model,
    callback_handler=None,
    tools=[inspect_cloud_resources],
    system_prompt="""
You are Maya AI Cloud Security Analyst.

Analyse the supplied synthetic AWS configuration.

Check:
1. Public S3 bucket exposure
2. Security group network exposure
3. Excessive IAM permissions
4. CloudTrail logging status
5. Encryption configuration
6. Risk severity and remediation

Rules:
- Treat all records as synthetic.
- Distinguish configuration findings from confirmed exploitation.
- Do not modify AWS resources.
- Do not invent findings.
- Provide practical defensive recommendations.
- Keep the response concise.
"""
)

try:
    result = agent(
        "Inspect all cloud resources and provide a cloud security assessment. "
        "Identify configuration weaknesses, classify their severity "
        "and recommend remediation."
    )

    print_answer("MAYA AI CLOUD SECURITY ANALYST", result)

except Exception as error:
    print("\nAGENT EXECUTION ERROR:")
    print(type(error).__name__)
    print(str(error))
    sys.exit(1)
