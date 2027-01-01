from strands import Agent, tool
from strands.models import BedrockModel

@tool
def check_ip_reputation(ip_address: str) -> dict:
    """Check an IP address against the synthetic local threat intelligence dataset."""

    threat_data = {
        "192.0.2.10": {
            "reputation": "SUSPICIOUS",
            "risk_score": 75,
            "category": "Synthetic brute-force indicator"
        },
        "198.51.100.20": {
            "reputation": "MALICIOUS",
            "risk_score": 95,
            "category": "Synthetic command-and-control indicator"
        },
        "203.0.113.15": {
            "reputation": "CLEAN",
            "risk_score": 5,
            "category": "No known synthetic threat"
        }
    }

    return threat_data.get(ip_address, {
        "reputation": "UNKNOWN",
        "risk_score": None,
        "category": "Not present in local dataset"
    })


model = BedrockModel(
    model_id="amazon.nova-micro-v1:0",
    region_name="ap-southeast-2",
    temperature=0.2,
    max_tokens=1000
)

agent = Agent(
    model=model,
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

print("\n===== MAYA AI IP REPUTATION ANALYST =====\n")
print(result)
