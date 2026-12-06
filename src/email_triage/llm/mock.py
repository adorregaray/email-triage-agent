"""Deterministic triage rules. Zero network, zero cost.

Not a toy: having a rule-based fallback means the full pipeline can be
demoed, tested in CI, and developed offline. It also documents what we
EXPECT the model to conclude — useful later for evals.
"""
from ..mail.base import Email
from .base import Decision


class MockLLMProvider:
    name = "mock"

    def triage(self, email: Email) -> Decision:
        text = f"{email.sender} {email.subject} {email.body_preview}".lower()

        if any(w in text for w in ("won", "prize", "lottery", "bank details", "claim")):
            return Decision("suspicious", "money bait + request for personal data",
                            "do not reply, mark as phishing")
        if any(w in text for w in ("oauth", "security alert", "new sign-in", "authorized")):
            return Decision("action", "security notice about account access",
                            "verify it was you")
        if "noreply" in text or "newsletter" in text or "weekly" in text:
            return Decision("newsletter", "bulk sender, no action requested",
                            "read later")
        if any(w in text for w in ("ceo", "board", "deadline", "blocking", "urgent")):
            return Decision("urgent", "key sender and/or hard deadline",
                            "reply today")
        if any(w in text for w in ("alert", "priority: high", "exceeded", "assigned to: you")):
            return Decision("action", "operational issue assigned to you",
                            "investigate today")
        if "?" in email.body_preview:
            return Decision("action", "someone is waiting for an answer",
                            "reply when possible")
        return Decision("fyi", "informational, no response needed", "archive")
