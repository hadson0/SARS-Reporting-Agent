"""Centralized configuration: paths and settings."""

import os
from datetime import datetime
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT: Path = Path(__file__).parent.parent
DATA_DIR: Path = PROJECT_ROOT / "data"
DB_PATH: Path = DATA_DIR / "sars.db"
OUTPUT_BASE_DIR: Path = PROJECT_ROOT / "outputs"

_current_output_dir: Path | None = None


class Settings(BaseSettings):
    """Application settings loaded from environment/.env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(default="")
    tavily_api_key: str = Field(default="")
    model_name: str = Field(default="gpt-4o")
    model_name_mini: str = Field(default="gpt-4o-mini")
    dev_mode: bool = Field(default=False)


settings = Settings()


def is_dev_mode() -> bool:
    """Check if running in development mode."""
    return settings.dev_mode or os.environ.get("DEV_MODE", "").lower() in ("true")


def create_output_dir() -> Path:
    """Create timestamped output directory for this run."""
    global _current_output_dir
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    _current_output_dir = OUTPUT_BASE_DIR / timestamp
    _current_output_dir.mkdir(parents=True, exist_ok=True)
    return _current_output_dir


def get_output_dir() -> Path:
    """Get current run's output directory, creating if needed."""
    global _current_output_dir
    if _current_output_dir is None:
        return create_output_dir()
    return _current_output_dir


OUTPUT_DIR = OUTPUT_BASE_DIR
