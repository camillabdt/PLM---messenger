"""Long-term user memory persisted as JSON."""

import json
from pathlib import Path
from typing import Any


class UserMemory:
    """Persist user preferences and profile information."""

    def __init__(self, memory_path: str = "data/processed/user_memory.json") -> None:
        """Initialize long-term memory."""
        self.memory_path = Path(memory_path)
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict[str, Any]:
        """Load user memory from disk."""
        if not self.memory_path.exists():
            return {}

        with self.memory_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def save(self, data: dict[str, Any]) -> None:
        """Save user memory to disk."""
        with self.memory_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def update(self, key: str, value: Any) -> None:
        """Update a single memory entry."""
        data = self.load()
        data[key] = value
        self.save(data)

    def as_context(self) -> str:
        """Return memory as readable context."""
        data = self.load()

        if not data:
            return "Nenhuma informação persistente do usuário foi salva ainda."

        return "\n".join(f"{key}: {value}" for key, value in data.items())
