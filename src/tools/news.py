"""News Search Tool (Latency-Optimized)."""

from crewai.tools import tool
from tavily import TavilyClient

from src.config import settings

TRUSTED_DOMAINS = [
    "g1.globo.com",
    "saude.gov.br",
    "fiocruz.br",
]


@tool
def crew_search_news(query: str) -> str:
    """Search Brazilian health news. Returns 3 results max.

    Args:
        query: Search query in Portuguese.

    Returns:
        Title, URL, and brief content for each result.
    """
    if not settings.tavily_api_key:
        return "Error: TAVILY_API_KEY not configured."

    try:
        client = TavilyClient(api_key=settings.tavily_api_key)
        response = client.search(
            query=query,
            search_depth="basic",  # Faster than "advanced"
            include_domains=TRUSTED_DOMAINS,
            max_results=3,  # Reduced from 5 for speed
        )

        if not response.get("results"):
            return "No news found."

        return "\n---\n".join(
            f"Title: {r.get('title')}\nURL: {r.get('url')}\nContent: {r.get('content', '')[:200]}"
            for r in response["results"]
        )
    except Exception as e:
        return f"Error: {e}"
