"""Memory Agent: conversation history and long-term memory for UniBot.

This agent is the system's "good memory". It is responsible for three things:

1. **Session memory** - keeping a conversation coherent by recalling the
   literal message history of the current session (``session_id``).
2. **Long-term memory** - persisting consolidated facts about the user
   (preferences, names, course, habits) across sessions (``user_id``).
3. **Retrieval** - returning the stored facts so other parts of the system
   can personalise their answers.

Both kinds of state live in a database supplied by an injected
:class:`~src.memory.providers.MemoryStoreProvider`, so the agent depends on an
abstraction rather than a concrete database (Dependency Inversion) and a new
backend can be plugged in without changing this class (Open/Closed Principle).
"""

from agno.agent import Agent
from agno.memory import MemoryManager
from agno.models.groq import Groq

from src.memory.providers import MemoryStoreProvider, SqliteMemoryStoreProvider
from src.memory.schemas import MemoryRecord

DEFAULT_MODEL_ID = "llama-3.3-70b-versatile"
DEFAULT_HISTORY_RUNS = 10
MAX_CHAT_ATTEMPTS = 3

MEMORY_AGENT_INSTRUCTIONS = [
    "You are UniBot's memory-aware assistant for UNIPAMPA students.",
    "Use the conversation history to stay coherent within the current session.",
    "Use the stored long-term memories to personalise your answers.",
    "Remember durable facts about the user: name, course, preferences and habits.",
    "Do not store transient or sensitive data such as passwords or one-off questions.",
    "Answer in Portuguese (pt-BR), in a concise and friendly tone.",
]


class MemoryAgent:
    """Manages conversation history and long-term memories for a user.

    The persistence backend is injected as a
    :class:`~src.memory.providers.MemoryStoreProvider`, defaulting to SQLite.
    The same database handle backs both the underlying Agno ``Agent`` and the
    ``MemoryManager`` used for retrieval, keeping a single source of truth.
    """

    def __init__(
        self,
        store: MemoryStoreProvider | None = None,
        model_id: str = DEFAULT_MODEL_ID,
    ) -> None:
        self._store = store or SqliteMemoryStoreProvider()
        self._db = self._store.get_db()
        self._memory_manager = MemoryManager(model=Groq(id=model_id), db=self._db)
        self._agent = self._build_agent(model_id)

    def _build_agent(self, model_id: str) -> Agent:
        """Assemble the underlying Agno agent wired to the shared database.

        ``add_history_to_context`` enables session memory (the literal message
        history), while ``enable_agentic_memory`` + ``add_memories_to_context``
        enable long-term memory: the agent decides which durable facts to store
        and reads existing ones back into the prompt on every run.
        """
        return Agent(
            name="Memory Agent",
            model=Groq(id=model_id),
            db=self._db,
            memory_manager=self._memory_manager,
            instructions=MEMORY_AGENT_INSTRUCTIONS,
            enable_agentic_memory=True,
            add_memories_to_context=True,
            add_history_to_context=True,
            num_history_runs=DEFAULT_HISTORY_RUNS,
            markdown=True,
        )

    def chat(self, message: str, *, user_id: str, session_id: str) -> str:
        """Reply to ``message`` with session history and long-term memory active.

        Durable facts mentioned by the user are captured automatically. Retries
        on transient failures: Groq's Llama models occasionally emit a malformed
        tool call that the API rejects. If every attempt fails, a clear fallback
        message is returned instead of raising, so callers always get a reply.
        """
        for _ in range(MAX_CHAT_ATTEMPTS):
            reply = self._chat_once(message, user_id=user_id, session_id=session_id)
            if reply is not None:
                return reply
        return self._fallback_reply()

    def _chat_once(
        self, message: str, *, user_id: str, session_id: str
    ) -> str | None:
        """Run a single chat attempt, returning None on a recoverable failure."""
        try:
            response = self._agent.run(
                message, user_id=user_id, session_id=session_id
            )
        except Exception:
            return None
        content = response.content
        return content if isinstance(content, str) and content else None

    def recall(
        self,
        *,
        user_id: str,
        query: str | None = None,
        limit: int | None = None,
    ) -> list[MemoryRecord]:
        """Return the long-term memories stored for ``user_id``.

        With a ``query``, performs a semantic search over the stored facts;
        without one, returns all of them. Results are mapped to the typed
        :class:`MemoryRecord` contract so consumers never touch Agno internals.
        """
        if query:
            memories = self._memory_manager.search_user_memories(
                query=query, user_id=user_id, limit=limit
            )
        else:
            memories = self._memory_manager.get_user_memories(user_id=user_id) or []
            if limit is not None:
                memories = memories[:limit]
        return [self._to_record(m) for m in memories]

    def forget(self, *, user_id: str) -> None:
        """Delete every long-term memory stored for ``user_id``.

        Session history is left untouched; this only clears the consolidated
        facts (e.g. when a user asks to be forgotten).
        """
        self._memory_manager.clear_user_memories(user_id=user_id)

    @staticmethod
    def _to_record(memory) -> MemoryRecord:
        """Map an Agno ``UserMemory`` onto the public :class:`MemoryRecord`."""
        return MemoryRecord(
            memory=memory.memory,
            topics=memory.topics or [],
            memory_id=memory.memory_id,
        )

    @staticmethod
    def _fallback_reply() -> str:
        """Message used when the agent cannot complete a chat turn."""
        return (
            "Não consegui processar a mensagem no momento. "
            "Tente novamente ou reformule a pergunta."
        )
