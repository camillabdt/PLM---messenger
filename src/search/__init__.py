"""Search Agent package: external-search fallback for UniBot."""

from src.search.providers import SearchToolProvider, TavilySearchProvider
from src.search.schemas import Citation, SearchResponse
from src.search.search_agent import SearchAgent

__all__ = [
    "Citation",
    "SearchResponse",
    "SearchAgent",
    "SearchToolProvider",
    "TavilySearchProvider",
]
