"""Data contracts exchanged with the Memory Agent.

These models form the typed interface the orchestrator depends on. They keep
the agent's retrieval output stable and decouple consumers from Agno's
internal ``UserMemory`` representation, mirroring the contract-first approach
already used by the Search Agent (``src/search/schemas.py``).
"""

from pydantic import BaseModel, Field


class MemoryRecord(BaseModel):
    """A single long-term fact remembered about a user.

    Long-term memory stores consolidated knowledge (preferences, names,
    habits) extracted across sessions, as opposed to the literal message
    history of a single conversation.
    """

    memory: str = Field(
        description="The consolidated fact remembered about the user.",
    )
    topics: list[str] = Field(
        default_factory=list,
        description="Optional labels categorizing the fact (e.g. 'curso', 'preferência').",
    )
    memory_id: str | None = Field(
        default=None,
        description="Backend identifier of the stored memory, when available.",
    )
