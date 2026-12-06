"""Audit log: every decision the agent makes, written down with its why.

Format is JSONL (one JSON object per line) — append-only, easy to grep,
easy to load into anything later. The file lives in logs/ (gitignored:
it may contain real email metadata).
"""
import json
import time

from .config import PROJECT_ROOT
from .llm.base import Decision
from .mail.base import Email

AUDIT_FILE = PROJECT_ROOT / "logs" / "audit.jsonl"


def log_decision(email: Email, decision: Decision, model: str) -> None:
    AUDIT_FILE.parent.mkdir(exist_ok=True)
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "email_id": email.id,
        "sender": email.sender,
        "subject": email.subject,
        "category": decision.category,
        "reason": decision.reason,
        "suggestion": decision.suggestion,
        "model": model,
    }
    with AUDIT_FILE.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
