"""Centralized Configuration.

Provides paths and settings for the SARS Reporting Agent.
"""

import os
from datetime import datetime
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "sars.db"
OUTPUT_BASE_DIR = PROJECT_ROOT / "outputs"

# Current run's output directory (set at runtime)
_current_output_dir: Path | None = None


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
    """Check if running in development mode."""
    return settings.dev_mode or os.environ.get("DEV_MODE", "").lower() in ("true", "1", "yes")


def create_output_dir() -> Path:
    """Create a new timestamped output directory for this run.

    Returns:
        Path to the new output directory (e.g., outputs/2026-01-02_13-45-30/)
    """
    global _current_output_dir
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    _current_output_dir = OUTPUT_BASE_DIR / timestamp
    _current_output_dir.mkdir(parents=True, exist_ok=True)
    return _current_output_dir


def get_output_dir() -> Path:
    """Get the current run's output directory.

    If not yet created, creates a new timestamped directory.

    Returns:
        Path to the current output directory.
    """
    global _current_output_dir
    if _current_output_dir is None:
        return create_output_dir()
    return _current_output_dir


# Legacy compatibility
OUTPUT_DIR = OUTPUT_BASE_DIR
