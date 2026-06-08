"""Pluggable external-search backends for the Search Agent.

Each provider exposes the Agno tools the agent calls to query the web. A new
backend (a different search API, a custom retriever, ...) is added by
implementing :class:`SearchToolProvider`, without touching the agent itself
(Open/Closed Principle). The agent receives a provider through its
constructor and depends only on this abstraction (Dependency Inversion).
"""

from abc import ABC, abstractmethod
from typing import Literal

from agno.tools import Toolkit
from agno.tools.tavily import TavilyTools


class SearchToolProvider(ABC):
    """Abstraction over an external-search backend."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier of the backend, used for logging and metadata."""

    @abstractmethod
    def get_tools(self) -> list[Toolkit]:
        """Return the Agno toolkits the agent uses to search the web."""


class TavilySearchProvider(SearchToolProvider):
    """External search backed by the Tavily API.

    Reads ``TAVILY_API_KEY`` from the environment when no key is supplied.
    """

    def __init__(
        self,
        api_key: str | None = None,
        search_depth: Literal["basic", "advanced"] = "advanced",
        max_tokens: int = 6000,
    ) -> None:
        self._tools = TavilyTools(
            api_key=api_key,
            search_depth=search_depth,
            max_tokens=max_tokens,
        )

    @property
    def name(self) -> str:
        """Return the backend identifier."""
        return "tavily"

    def get_tools(self) -> list[Toolkit]:
        """Return the Tavily toolkit wrapped in a list for the agent."""
        return [self._tools]
