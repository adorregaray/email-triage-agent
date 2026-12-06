"""Real triage with Claude via the official Anthropic SDK.

One API call per email: the prompt carries the category definitions and
the email's fields; Claude answers with a single JSON object that we
validate before trusting (see triage.py).
"""
import json

import anthropic

from ..mail.base import Email
from .base import CATEGORIES, Decision

PROMPT = """You are an email triage assistant. Classify the email below
into exactly one category:

- urgent: real request, time-critical, from a sender that matters
- action: needs something from me, but not today
- newsletter: bulk/recurring content, no action requested
- suspicious: phishing, scam, or social-engineering patterns
- fyi: informational only, no response needed

Email:
  from: {sender}
  subject: {subject}
  received: {received}
  preview: {preview}

Answer with ONLY a JSON object, no other text:
{{"category": "<one of: urgent|action|newsletter|suspicious|fyi>",
  "reason": "<one short sentence citing the evidence>",
  "suggestion": "<one short next step>"}}"""


class ClaudeLLMProvider:
    def __init__(self, model: str) -> None:
        self.name = f"claude ({model})"
        self.model = model
        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY

    def triage(self, email: Email) -> Decision:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{
                "role": "user",
                "content": PROMPT.format(
                    sender=email.sender, subject=email.subject,
                    received=email.received, preview=email.body_preview[:500],
                ),
            }],
        )
        text = next(b.text for b in response.content if b.type == "text")
        # The model may wrap the JSON in markdown fences — strip them.
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
        data = json.loads(text)
        category = str(data.get("category", "")).lower()
        if category not in CATEGORIES:
            raise ValueError(f"model returned unknown category: {category!r}")
        return Decision(
            category=category,
            reason=str(data.get("reason", "")),
            suggestion=str(data.get("suggestion", "")),
        )
