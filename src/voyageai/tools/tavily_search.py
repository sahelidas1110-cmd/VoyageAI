from tavily import TavilyClient

from voyageai.config import settings
from voyageai.schemas.research import ResearchResult


def search_web(query: str, max_results: int = 5) -> dict:
    """Search the web using the Tavily Search API."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if max_results < 1:
        raise ValueError("max_results must be at least 1.")

    if max_results > 10:
        raise ValueError("max_results cannot exceed 10.")

    if not settings.tavily_api_key:
        raise ValueError("TAVILY_API_KEY is not configured.")

    client = TavilyClient(api_key=settings.tavily_api_key)

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=max_results,
    )

    return response


def search_research(
    query: str,
    max_results: int = 5,
) -> list[ResearchResult]:
    """Search the web and return validated research results."""

    response = search_web(query, max_results)

    research_results = []

    for result in response.get("results", []):
        try:
            research = ResearchResult.model_validate(
                {
                    "title": result["title"],
                    "url": result["url"],
                    "content": result["content"],
                    "score": result["score"],
                }
            )
            research_results.append(research)

        except (KeyError, ValueError):
            continue

    return research_results
