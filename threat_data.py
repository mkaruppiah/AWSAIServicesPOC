"""Synthetic threat intelligence shared by the IP agent and the dashboard."""

THREAT_DATA = {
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

UNKNOWN = {
    "reputation": "UNKNOWN",
    "risk_score": None,
    "category": "Not present in local dataset"
}


def lookup(ip_address):
    return dict(THREAT_DATA.get(ip_address, UNKNOWN))
