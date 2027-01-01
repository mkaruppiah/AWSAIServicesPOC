from agent_output import print_answer
from strands import Agent, tool
from strands.models import BedrockModel
from threat_data import lookup

@tool
def check_ip_reputation(ip_address: str) -> dict:
    """Check an IP address against the synthetic local threat intelligence dataset."""

    return lookup(ip_address)


model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.2,
    max_tokens=1000
)

agent = Agent(
    model=model,
    callback_handler=None,
    tools=[check_ip_reputation],
    system_prompt="""
You are Maya AI Security Analyst.
Use the IP reputation tool when an IP address is supplied.
Clearly distinguish synthetic intelligence data from verified real-world intelligence.
Never claim that synthetic indicators represent actual malicious infrastructure.
Provide concise defensive recommendations.
"""
)

result = agent(
    "Investigate the synthetic IP address 198.51.100.20. "
    "Check its reputation and explain the risk and recommended defensive actions."
)

print_answer("MAYA AI IP REPUTATION ANALYST", result)
