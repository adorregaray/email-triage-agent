"""Command-line entry point.

Usage:
    email-triage list [N]   show the N most recent inbox messages (default 10)
"""
import sys

from .config import Config
from .mail import get_provider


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


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] != "list":
        print(__doc__.strip())
        raise SystemExit(1)
    limit = int(args[1]) if len(args) > 1 else 10
    cmd_list(Config(), limit)


if __name__ == "__main__":
    main()
