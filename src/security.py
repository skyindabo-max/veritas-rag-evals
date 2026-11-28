import re
from typing import List, Dict

PII_PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "PHONE": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
}

def redact_pii(text: str) -> tuple[str, list[str]]:
    """Scrubs PII before sending text to external LLMs."""
    triggered = []
    cleaned = text
    for label, pattern in PII_PATTERNS.items():
        if re.search(pattern, cleaned):
            triggered.append(label)
            cleaned = re.sub(pattern, f"[REDACTED_{label}]", cleaned)
    return cleaned, triggered

def filter_docs_by_role(docs: List[Dict], user_role: str) -> List[Dict]:
    """Enforces RBAC: user sees 'public' docs + docs matching their role (or all if 'admin')."""
    if user_role == "admin":
        return docs
    return [d for d in docs if d["role"] in ("public", user_role)]
