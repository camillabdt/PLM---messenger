"""Pluggable persistence backends for the Memory Agent.

Both conversation history (per session) and long-term user memories (across
sessions) need somewhere to live. Agno persists both through a single ``BaseDb``
handle, so this module abstracts *which* database backs the agent.

A new backend (Postgres, MongoDB, Redis, ...) is added by implementing
:class:`MemoryStoreProvider`, without touching the agent itself (Open/Closed
Principle). The agent receives a provider through its constructor and depends
only on this abstraction (Dependency Inversion), exactly like the Search
Agent does with :class:`~src.search.providers.SearchToolProvider`.
"""

from abc import ABC, abstractmethod

from agno.db.base import BaseDb
from agno.db.sqlite import SqliteDb

DEFAULT_DB_FILE = "unibot_memory.db"


class MemoryStoreProvider(ABC):
    """Abstraction over the database that persists sessions and memories."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier of the backend, used for logging and metadata."""

    @abstractmethod
    def get_db(self) -> BaseDb:
        """Return the Agno database handle for sessions and user memories."""


class SqliteMemoryStoreProvider(MemoryStoreProvider):
    """Persistence backed by a single-file SQLite database.

    SQLite needs no server and stores everything in one file, which makes it
    a good default for the project. Agno creates and manages the required
    schema (sessions, messages, memories) automatically from the ``db_file``.
    """

    def __init__(self, db_file: str = DEFAULT_DB_FILE) -> None:
        self._db = SqliteDb(db_file=db_file)

    @property
    def name(self) -> str:
        """Return the backend identifier."""
        return "sqlite"

    def get_db(self) -> BaseDb:
        """Return the SQLite-backed database handle."""
        return self._db
