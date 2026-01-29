"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Dandy - AI Dungeon Master"
    debug: bool = False
    api_prefix: str = "/api/v1"

    # Neo4j Graph Database
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"

    # PostgreSQL (for users, campaigns metadata)
    postgres_uri: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/dandy"

    # Redis (for Celery task queue)
    redis_url: str = "redis://localhost:6379/0"

    # LLM Provider Selection
    # Options: "claude" (Anthropic API), "ollama" (local)
    llm_provider: Literal["claude", "ollama"] = "ollama"

    # Anthropic Claude API (used when llm_provider = "claude")
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"

    # Ollama Local LLM (used when llm_provider = "ollama")
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    # File Storage
    upload_dir: Path = Path("./uploads")
    max_upload_size_mb: int = 50

    @property
    def upload_path(self) -> Path:
        """Ensure upload directory exists and return path."""
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        return self.upload_dir


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
