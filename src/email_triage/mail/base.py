"""The contract every mail source must honor.

The agent is written against this interface only. Swapping a simulated
inbox for a real Microsoft Graph mailbox is a config change, not a code
change — which also means the whole pipeline can be demoed and tested
with zero credentials.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Email:
    id: str
    sender: str
    subject: str
    received: str
    is_read: bool
    body_preview: str


class MailProvider(Protocol):
    def list_inbox(self, limit: int = 10) -> list[Email]:
        """Return the most recent messages in the inbox."""
        ...
