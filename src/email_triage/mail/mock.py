"""Simulated inbox backed by a JSON file. No network, no credentials."""
import json

from ..config import PROJECT_ROOT
from .base import Email

MOCK_FILE = PROJECT_ROOT / "data" / "mock_emails.json"


class MockMailProvider:
    def list_inbox(self, limit: int = 10) -> list[Email]:
        raw = json.loads(MOCK_FILE.read_text())
        return [
            Email(
                id=m["id"],
                sender=m["from"],
                subject=m["subject"],
                received=m["received"],
                is_read=m["is_read"],
                body_preview=m["body_preview"],
            )
            for m in raw[:limit]
        ]
