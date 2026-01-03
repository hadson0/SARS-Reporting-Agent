"""News search tool with retry logic."""

import time

import structlog
from crewai.tools import tool
from tavily import TavilyClient

from src.config import settings

log = structlog.get_logger()

TRUSTED_DOMAINS = [
    # Official government & research
    "gov.br",
    "saude.gov.br",
    "fiocruz.br",
    "butantan.gov.br",
    "anvisa.gov.br",
    # Major news outlets
    "g1.globo.com",
    "uol.com.br",
    "folha.uol.com.br",
    "estadao.com.br",
    "cnnbrasil.com.br",
    "bbc.com",
    # Health-focused
    "drauziovarella.uol.com.br",
    "veja.abril.com.br",
]

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 1.0


@tool
def crew_search_news(query: str) -> str:
    """Search Brazilian health news. Returns up to 3 results.

    Args:
        query: Search query in Portuguese.

    Returns:
        Formatted news results with title, URL, and content snippet.
    """
    if not settings.tavily_api_key:
        log.warning("tavily_api_key_missing")
        return "Error: TAVILY_API_KEY not configured."

    log.info("news_search_started", query=query)
    last_error: Exception | None = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            client = TavilyClient(api_key=settings.tavily_api_key)
            response = client.search(
                query=query,
                search_depth="basic",
                include_domains=TRUSTED_DOMAINS,
                max_results=3,
            )

            if not response.get("results"):
                log.info("news_search_no_results", query=query)
                return "No news found."

            results = "\n---\n".join(
                f"Title: {r.get('title')}\nURL: {r.get('url')}\nContent: {r.get('content', '')[:200]}"
                for r in response["results"]
            )

            log.info("news_search_completed", result_count=len(response["results"]))
            return results

        except (ConnectionError, TimeoutError) as e:
            last_error = e
            log.warning("news_search_retry", attempt=attempt, error=str(e))
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS * attempt)

        except ValueError as e:
            log.error("news_search_value_error", error=str(e))
            return f"Error: Invalid response - {e}"

        except RuntimeError as e:
            log.error("news_search_runtime_error", error=str(e))
            return f"Error: API error - {e}"

    log.error("news_search_failed", max_retries=MAX_RETRIES, error=str(last_error))
    return f"Error: Search failed after {MAX_RETRIES} attempts"
