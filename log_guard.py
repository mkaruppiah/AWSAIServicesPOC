"""Validate log records before a model sees them, and set a minimum severity in code."""

import ipaddress
import re

FAILED_LIMIT = 20  # lab value: failed sign-ins from one source

PATTERNS = {
    "event_id": r"[A-Za-z0-9_-]{1,32}",
    "timestamp": r"[0-9T:.+Z-]{10,35}",
    "username": r"[A-Za-z0-9._@$\\-]{1,64}",
    "event_type": r"FAILED_LOGIN|SUCCESSFUL_LOGIN",
}
REJECTED = "[REJECTED]"


def _valid(field, value):
    if field == "count":
        return type(value) is int and value >= 0
    if not isinstance(value, str):
        return False
    if field == "source_ip":
        # An IPv6 zone ID (after %) can carry free text.
        if "%" in value:
            return False
        try:
            ipaddress.ip_address(value)
            return True
        except ValueError:
            return False
    return re.fullmatch(PATTERNS[field], value) is not None


def screen(records):
    """Return (safe records, rejected field names, minimum severity).

    Only the known fields are passed on. Anything that fails validation is replaced.
    """
    safe, rejected, failed = [], [], {}

    for number, record in enumerate(records, start=1):
        clean = {}
        for field in ("event_id", "timestamp", "source_ip", "username", "event_type", "count"):
            value = record.get(field)
            if _valid(field, value):
                clean[field] = value
            else:
                clean[field] = REJECTED
                rejected.append(f"record {number}: {field}")
        safe.append(clean)

        # Totalled per source, so splitting attempts across records does not help.
        if clean["event_type"] == "FAILED_LOGIN" and clean["count"] != REJECTED:
            source = clean["source_ip"]
            failed[source] = failed.get(source, 0) + clean["count"]

    high = bool(rejected) or any(total >= FAILED_LIMIT for total in failed.values())
    return safe, rejected, "HIGH" if high else "LOW"
