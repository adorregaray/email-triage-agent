from .base import CATEGORIES, Decision, LLMProvider
from .mock import MockLLMProvider


def get_llm(config) -> LLMProvider:
    """Factory: same pattern as the mail side — the agent never knows
    whether the brain is Claude or canned rules."""
    if config.llm_provider == "claude":
        from .claude import ClaudeLLMProvider

        return ClaudeLLMProvider(config.llm_model)
    return MockLLMProvider()
