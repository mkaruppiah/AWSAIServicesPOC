import ipaddress
import re

PATTERNS = {
    "AWS_KEY": r"(?i)\b(?:AKIA|ASIA)[ -]?[0-9A-Z]{16}\b",
    "EMAIL":   r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "IP":      r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "PHONE":   r"\b\d{3}-\d{4}\b|\+91[ -]?\d{5}[ -]?\d{5}\b",
    "USER":    r"(?i)\bjohn\s+smith\b",
}
IPV6 = r"(?<![\w:])[0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7}(?![\w:])"

def hide_ipv6(match):
    try:
        ipaddress.ip_address(match.group())
        return "[IP]"
    except ValueError:
        return match.group()

def redact(text):
    text = re.sub(IPV6, hide_ipv6, text)
    for name, pattern in PATTERNS.items():
        text = re.sub(pattern, f"[{name}]", text)
    return text
