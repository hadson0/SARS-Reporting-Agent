"""Centralized Configuration.

Provides paths and settings for the SARS Reporting Agent.
"""

import os
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "sars.db"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """Application settings from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(default="")
    tavily_api_key: str = Field(default="")
    model_name: str = Field(default="gpt-4o")

    # Dev mode: enables verbose logging and detailed output
    dev_mode: bool = Field(default=False)


settings = Settings()


def is_dev_mode() -> bool:
    """Check if running in development mode.

    Can be set via:
    - DEV_MODE=true in .env
    - --dev CLI argument (handled in main.py)
    """
    return settings.dev_mode or os.environ.get("DEV_MODE", "").lower() in ("true", "1", "yes")
