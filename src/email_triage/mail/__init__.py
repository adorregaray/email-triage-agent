from .base import Email, MailProvider
from .mock import MockMailProvider


def get_provider(config) -> MailProvider:
    """Factory: picks the mail source from config, so the rest of the app
    never knows (or cares) whether emails are real or simulated."""
    if config.mail_provider == "graph":
        from .graph import GraphMailProvider

        return GraphMailProvider(config.require_client_id())
    return MockMailProvider()
