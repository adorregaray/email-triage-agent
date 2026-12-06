"""Command-line entry point.

Usage:
    email-triage list [N]   show the N most recent inbox messages (default 10)
    email-triage run  [N]   triage the N most recent messages with the LLM
"""
import sys

from .audit import AUDIT_FILE, log_decision
from .config import Config
from .llm import get_llm
from .mail import get_provider

COLORS = {"urgent": "31", "action": "33", "newsletter": "36",
          "suspicious": "35", "fyi": "90"}


def paint(category: str) -> str:
    return f"\033[1;{COLORS[category]}m[{category.upper()}]\033[0m"


def cmd_list(config: Config, limit: int) -> None:
    provider = get_provider(config)
    emails = provider.list_inbox(limit=limit)
    print(f"Inbox via '{config.mail_provider}' provider — {len(emails)} message(s)\n")
    for e in emails:
        status = " " if e.is_read else "●"
        print(f" {status} [{e.received}]  {e.sender}")
        print(f"   {e.subject}")
        preview = e.body_preview.replace("\n", " ")[:100]
        print(f"   {preview}\n")


def cmd_run(config: Config, limit: int) -> None:
    mail = get_provider(config)
    llm = get_llm(config)
    emails = mail.list_inbox(limit=limit)
    print(f"Triaging {len(emails)} message(s) with '{llm.name}' LLM…\n")
    for e in emails:
        decision = llm.triage(e)
        log_decision(e, decision, llm.name)
        print(f" {paint(decision.category):24} {e.sender}")
        print(f"   {e.subject[:70]}")
        print(f"   → {decision.suggestion}  ({decision.reason})\n")
    print(f"Done — {len(emails)} decision(s) logged to {AUDIT_FILE.relative_to(AUDIT_FILE.parents[1])}")


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] not in ("list", "run"):
        print(__doc__.strip())
        raise SystemExit(1)
    limit = int(args[1]) if len(args) > 1 else 10
    config = Config()
    if args[0] == "list":
        cmd_list(config, limit)
    else:
        cmd_run(config, limit)


if __name__ == "__main__":
    main()
