"""Data contracts exchanged with the Search Agent.

These models form the typed interface the orchestrator depends on, keeping
the agent's output stable and making the external origin of every answer
explicit (Requisito Funcional 3 - fallback de busca externa).
"""

from pydantic import BaseModel, Field


class Citation(BaseModel):
    """A single external source backing a search answer."""

    title: str = Field(description="Human-readable title of the source page.")
    url: str = Field(description="Canonical URL of the source.")


class SearchResponse(BaseModel):
    """Structured answer produced from an external web search.

    The Search Agent is the fallback used when the institutional corpus
    (handled by the RAG Agent) cannot answer a question, so every field
    keeps the external origin explicit to whoever consumes the response.
    """

    answer: str = Field(
        description="Concise answer grounded in external sources, written in Portuguese.",
    )
    citations: list[Citation] = Field(
        default_factory=list,
        description="External sources (title and URL) used to build the answer.",
    )
    is_external: bool = Field(
        default=True,
        description="Always True: marks the answer as coming from outside the corpus.",
    )
