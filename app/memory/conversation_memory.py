"""Short-term conversation memory for a chat session."""

from dataclasses import dataclass, field


@dataclass
class Message:
    """A single conversation message."""

    role: str
    content: str


@dataclass
class ConversationMemory:
    """Store conversation history during a session."""

    messages: list[Message] = field(default_factory=list)

    def add_user_message(self, content: str) -> None:
        """Add a user message to the session history."""
        self.messages.append(Message(role="user", content=content))

    def add_assistant_message(self, content: str) -> None:
        """Add an assistant message to the session history."""
        self.messages.append(Message(role="assistant", content=content))

    def get_recent_context(self, limit: int = 6) -> str:
        """Return the most recent messages as formatted context."""
        recent_messages = self.messages[-limit:]

        return "\n".join(
            f"{message.role}: {message.content}" for message in recent_messages
        )
