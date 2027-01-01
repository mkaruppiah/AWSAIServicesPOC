"""Cloud posture checks shared by the dashboard and the command line.

Missing data fails a check: a control that cannot be proven is not a pass.
"""

OPEN_TO_WORLD = {"0.0.0.0/0", "::/0"}


def _flag(value, on, off):
    if value is True:
        return on
    if value is False:
        return off
    return "Not set"


def _ssh_sources(resource):
    """Sources allowed to reach port 22, or None if no rules are recorded."""
    if "inbound_rules" in resource:
        return [rule.get("source") for rule in resource["inbound_rules"]
                if rule.get("port") == 22]
    if "open_ports" in resource:
        return [resource.get("source")] if 22 in resource["open_ports"] else []
    return None


def _checks_for(resource):
    """Yield (control, observed value, passed) for one resource."""
    kind = resource.get("resource_type")

    if kind == "S3_BUCKET":
        public = resource.get("public_access")
        encrypted = resource.get("encryption")
        yield "S3 public access", _flag(public, "Public", "Blocked"), public is False
        yield "S3 encryption", _flag(encrypted, "On", "Off"), encrypted is True

    elif kind == "SECURITY_GROUP":
        sources = _ssh_sources(resource)
        if sources is None:
            yield "SSH access restriction", "Not set", False
        else:
            passed = all(s and s not in OPEN_TO_WORLD for s in sources)
            shown = ", ".join(str(s) for s in sources) or "SSH closed"
            yield "SSH access restriction", shown, passed

    elif kind == "IAM_ROLE":
        policy = resource.get("policy")
        passed = bool(policy) and policy != "AdministratorAccess"
        yield "IAM least privilege", policy or "Not set", passed

    elif kind == "CLOUDTRAIL":
        enabled = resource.get("enabled")
        encrypted = resource.get("log_encryption")
        yield "CloudTrail logging", _flag(enabled, "On", "Off"), enabled is True
        yield "CloudTrail encryption", _flag(encrypted, "On", "Off"), encrypted is True


def evaluate(data):
    return [
        {
            "resource_id": resource.get("resource_id"),
            "resource": resource.get("name"),
            "control": control,
            "value": value,
            "passed": passed,
        }
        for resource in data.get("resources", [])
        for control, value, passed in _checks_for(resource)
    ]


def summarise(checks):
    total = len(checks)
    passed = sum(1 for check in checks if check["passed"])
    score = round(passed / total * 100, 1) if total else 0
    return {"score": score, "passed": passed, "total": total}
