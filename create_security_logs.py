import json

logs = [
    {
        "event_id": "LOG001",
        "timestamp": "2027-01-01T09:00:00Z",
        "source_ip": "192.0.2.10",
        "username": "admin",
        "event_type": "FAILED_LOGIN",
        "count": 25
    },
    {
        "event_id": "LOG002",
        "timestamp": "2027-01-01T09:05:00Z",
        "source_ip": "198.51.100.20",
        "username": "service_account",
        "event_type": "FAILED_LOGIN",
        "count": 40
    },
    {
        "event_id": "LOG003",
        "timestamp": "2027-01-01T09:10:00Z",
        "source_ip": "203.0.113.15",
        "username": "testuser",
        "event_type": "SUCCESSFUL_LOGIN",
        "count": 1
    }
]

with open("security_logs.json", "w") as file:
    json.dump(logs, file, indent=4)

print("Synthetic security log database created successfully.")
print("Total log records:", len(logs))
