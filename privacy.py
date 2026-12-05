import re

_AADHAAR = re.compile(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)")
_PAN = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.I)
_PHONE = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)")
_ACCOUNT = re.compile(r"(?<!\d)\d{9,18}(?!\d)")


def redact_sensitive(text: str) -> str:
    """Mask ID, phone and account numbers before text is sent to an external LLM."""
    text = _AADHAAR.sub("[AADHAAR REDACTED]", text)
    text = _PAN.sub("[PAN REDACTED]", text)
    text = _PHONE.sub("[PHONE REDACTED]", text)
    text = _ACCOUNT.sub("[NUMBER REDACTED]", text)
    return text