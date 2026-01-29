"""Ollama local LLM provider implementation."""

import logging

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.llm.base import BaseLLMProvider, LLMResponse

logger = logging.getLogger(__name__)


class OllamaProvider(BaseLLMProvider):
    """LLM provider using local Ollama server."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama3.1",
    ):
        """
        Initialize Ollama provider.

        Args:
            base_url: Ollama server URL (default: http://localhost:11434)
            model: Model to use (default: llama3.1)
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client = httpx.Client(timeout=300.0)  # 5 min timeout for large responses

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        max_tokens: int = 4096,
        temperature: float = 0.0,
    ) -> LLMResponse:
        """Generate completion using local Ollama."""
        logger.debug(f"Calling Ollama with model {self.model}")

        # Build the full prompt with system context
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
        }

        response = self._client.post(
            f"{self.base_url}/api/generate",
            json=payload,
        )
        response.raise_for_status()

        data = response.json()

        return LLMResponse(
            content=data.get("response", ""),
            model=self.model,
            input_tokens=data.get("prompt_eval_count"),
            output_tokens=data.get("eval_count"),
        )

    def get_model_name(self) -> str:
        """Get the Ollama model name."""
        return f"ollama/{self.model}"

    def is_available(self) -> bool:
        """Check if Ollama server is running and model is available."""
        try:
            response = self._client.get(f"{self.base_url}/api/tags")
            if response.status_code != 200:
                return False

            # Check if the specified model is available
            data = response.json()
            models = [m.get("name", "").split(":")[0] for m in data.get("models", [])]
            return self.model.split(":")[0] in models
        except Exception as e:
            logger.debug(f"Ollama not available: {e}")
            return False

    def pull_model(self) -> bool:
        """Pull the model if not already available."""
        try:
            logger.info(f"Pulling Ollama model: {self.model}")
            response = self._client.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model},
                timeout=600.0,  # 10 min for model download
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to pull model: {e}")
            return False

    def list_models(self) -> list[str]:
        """List available models on the Ollama server."""
        try:
            response = self._client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [m.get("name", "") for m in data.get("models", [])]
        except Exception:
            pass
        return []
