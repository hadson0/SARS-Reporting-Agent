"""SARS Reporting Agent.

Usage:
    uv run python -m src.main          # Production mode
    uv run python -m src.main --dev    # Development mode (verbose)
"""

import argparse
import os
import time

from dotenv import load_dotenv

load_dotenv()

import structlog

from src.agents import run_crew
from src.config import OUTPUT_DIR, is_dev_mode


def configure_logging(dev_mode: bool) -> None:
    """Configure structlog based on mode."""
    if dev_mode:
        # Dev mode: detailed logging with all info
        processors = [
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.dev.ConsoleRenderer(colors=True),
        ]
        log_level = 0  # Show all logs
    else:
        # Production mode: minimal logging
        processors = [
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="%H:%M:%S"),
            structlog.dev.ConsoleRenderer(colors=True),
        ]
        log_level = 20  # INFO level only

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="SARS Reporting Agent")
    parser.add_argument(
        "--dev",
        action="store_true",
        help="Run in development mode with verbose logging",
    )
    return parser.parse_args()


def main(dev_mode: bool = False) -> str:
    """Run the SARS Reporting Agent.

    Args:
        dev_mode: Enable verbose logging and detailed output.
    """
    # Set dev mode environment variable for agents to use
    if dev_mode:
        os.environ["DEV_MODE"] = "true"

    configure_logging(dev_mode)
    log = structlog.get_logger()

    if dev_mode:
        log.info("starting", mode="DEVELOPMENT", verbose=True)
    else:
        log.info("starting")

    start = time.perf_counter()
    result = run_crew(dev_mode=dev_mode)
    elapsed = round(time.perf_counter() - start, 1)

    if dev_mode:
        log.info("completed", seconds=elapsed, output_dir=str(OUTPUT_DIR))
    else:
        log.info("completed", seconds=elapsed)

    return result


if __name__ == "__main__":
    args = parse_args()
    dev = args.dev or is_dev_mode()

    report = main(dev_mode=dev)
    print("\n" + "=" * 60)
    print("RELATÓRIO SRAG")
    print("=" * 60 + "\n")
    print(report)
    print(f"\n📁 Output: {OUTPUT_DIR}")
