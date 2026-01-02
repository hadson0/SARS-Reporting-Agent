"""SARS Reporting Agent.

Usage: uv run python -m src.main
"""

import time

from dotenv import load_dotenv

load_dotenv()

import structlog

from src.agents import run_crew
from src.config import OUTPUT_DIR

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(colors=True),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(0),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

log = structlog.get_logger()


def main() -> str:
    """Run the SARS Reporting Agent."""
    log.info("starting")
    start = time.perf_counter()

    result = run_crew()

    log.info("completed", seconds=round(time.perf_counter() - start, 1))
    return result


if __name__ == "__main__":
    report = main()
    print("\n" + "=" * 60)
    print("RELATÓRIO SRAG")
    print("=" * 60 + "\n")
    print(report)
    print(f"\n📁 Output: {OUTPUT_DIR}")
