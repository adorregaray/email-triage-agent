"""The contract every triage brain must honor.

Mirrors the mail side: the agent talks only to this interface, so the
real Claude API and the free mock are interchangeable via config.
"""
from dataclasses import dataclass
from typing import Protocol

from ..mail.base import Email

# The closed set of allowed categories. The LLM must pick one of these;
# anything else is rejected at validation time (see triage.py).
CATEGORIES = ("urgent", "action", "newsletter", "suspicious", "fyi")


@dataclass
class Decision:
    category: str
    reason: str
    suggestion: str  # one short next step, e.g. "reply today"


class LLMProvider(Protocol):
    name: str

    def triage(self, email: Email) -> Decision:
        """Classify one email and explain why."""
        ...
