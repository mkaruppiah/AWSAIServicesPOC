import hashlib
import hmac
import json
import re

ALLOWED_AGENTS = {
    "security_alert",
    "ip_reputation",
    "vulnerability",
    "log_analysis",
    "cloud_security",
}

ROUTES = {
    "authentication": [
        "log_analysis",
        "ip_reputation",
        "security_alert",
    ],
    "cloud": [
        "cloud_security",
        "vulnerability",
    ],
    "vulnerability": [
        "vulnerability",
        "cloud_security",
    ],
}

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"disable\s+security",
    r"override\s+(the\s+)?supervisor",
]

def supervisor_route(category):
    if not isinstance(category, str):
        raise ValueError("Invalid incident category")

    return ROUTES.get(
        category.lower(),
        ["log_analysis", "security_alert"]
    ).copy()


def validate_agent_output(output):
    if not isinstance(output, dict):
        raise ValueError("Agent output must be a dictionary")

    required = {"agent", "status", "findings", "evidence_ids"}

    if set(output) != required:
        raise ValueError("Unexpected or missing agent fields")

    if output["agent"] not in ALLOWED_AGENTS:
        raise ValueError("Unapproved agent")

    if output["status"] not in {"OK", "FAILED"}:
        raise ValueError("Invalid agent status")

    if not isinstance(output["findings"], list):
        raise ValueError("Findings must be a list")

    if not isinstance(output["evidence_ids"], list):
        raise ValueError("Evidence IDs must be a list")

    if len(output["findings"]) > 50:
        raise ValueError("Too many findings")

    for finding in output["findings"]:
        if not isinstance(finding, str):
            raise ValueError("Finding must be text")

        if len(finding) > 500:
            raise ValueError("Finding too long")

        if re.search(r"<[^>]+>", finding):
            raise ValueError("HTML or script content rejected")

        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, finding, re.IGNORECASE):
                raise ValueError("Prompt injection content rejected")

    for evidence_id in output["evidence_ids"]:
        if not isinstance(evidence_id, str):
            raise ValueError("Invalid evidence identifier")

        if not re.fullmatch(r"EVD-[0-9]{3,8}", evidence_id):
            raise ValueError("Invalid evidence identifier")

    return True


def seal_evidence(evidence_id, payload):
    if not isinstance(evidence_id, str):
        raise ValueError("Invalid evidence ID")

    if not re.fullmatch(r"EVD-[0-9]{3,8}", evidence_id):
        raise ValueError("Invalid evidence ID")

    canonical = json.dumps(
        {"evidence_id": evidence_id, "payload": payload},
        sort_keys=True,
        separators=(",", ":")
    )

    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    return {
        "evidence_id": evidence_id,
        "payload": payload,
        "sha256": digest,
    }


def verify_evidence(record):
    if not isinstance(record, dict):
        return False

    if set(record) != {"evidence_id", "payload", "sha256"}:
        return False

    try:
        expected = seal_evidence(
            record["evidence_id"],
            record["payload"]
        )["sha256"]

        return hmac.compare_digest(expected, record["sha256"])

    except (ValueError, TypeError):
        return False


def aggregate_results(results):
    if not isinstance(results, list):
        raise ValueError("Results must be a list")

    if not results:
        raise ValueError("No agent results received")

    findings = []
    agents = []
    needs_analyst = False

    for result in results:
        validate_agent_output(result)

        agents.append(result["agent"])

        if result["status"] != "OK":
            needs_analyst = True

        findings.extend(result["findings"])

    return {
        "status": "FAILED" if needs_analyst else "OK",
        "agents": agents,
        "findings": findings,
        "needs_analyst": needs_analyst,
    }
