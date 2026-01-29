"""LLM provider abstraction layer.

Supports multiple LLM backends:
- Claude (Anthropic API) - for production/testing
- Ollama (local) - for development without API costs

Usage:
    from app.llm import get_llm_provider

    provider = get_llm_provider()
    response = provider.complete(
        prompt="Parse this text...",
        system_prompt="You are a D&D module parser...",
    )
    print(response.content)
"""

import logging

from app.llm.base import BaseLLMProvider, LLMProvider, LLMResponse
from app.llm.claude_provider import ClaudeProvider
from app.llm.ollama_provider import OllamaProvider

logger = logging.getLogger(__name__)

__all__ = [
    "BaseLLMProvider",
    "LLMProvider",
    "LLMResponse",
    "ClaudeProvider",
    "OllamaProvider",
    "get_llm_provider",
]


def get_llm_provider(
    provider: LLMProvider | str | None = None,
) -> BaseLLMProvider:
    """
    Factory function to get the configured LLM provider.

    Args:
        provider: Override the configured provider (optional)

    Returns:
        Configured LLM provider instance

    Raises:
        ValueError: If provider is not configured or unavailable
    """
    from app.core.config import get_settings

    settings = get_settings()

    # Determine which provider to use
    if provider is None:
        provider = settings.llm_provider
    elif isinstance(provider, str):
        provider = LLMProvider(provider)

    logger.info(f"Initializing LLM provider: {provider.value}")

    if provider == LLMProvider.CLAUDE:
        if not settings.anthropic_api_key:
            raise ValueError(
                "Claude provider requires ANTHROPIC_API_KEY environment variable"
            )
        return ClaudeProvider(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
        )

    elif provider == LLMProvider.OLLAMA:
        ollama = OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
        )

        if not ollama.is_available():
            available_models = ollama.list_models()
            if available_models:
                raise ValueError(
                    f"Ollama model '{settings.ollama_model}' not found. "
                    f"Available models: {', '.join(available_models)}. "
                    f"Run: ollama pull {settings.ollama_model}"
                )
            else:
                raise ValueError(
                    f"Ollama server not reachable at {settings.ollama_base_url}. "
                    "Make sure Ollama is running: ollama serve"
                )

        return ollama

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
