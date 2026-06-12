"""Standalone runner for the Memory Agent.

Exercises the agent in isolation from the rest of the UniBot system through a
small interactive REPL, so you can watch session history and long-term memory
build up across turns:

    uv run python -m src.memory                 # default user/session
    uv run python -m src.memory --user ana --session conversa-1

Type your messages and press Enter. Special commands:

    /lembrancas   list the long-term memories stored for the user
    /esquecer     delete every long-term memory of the user
    /sair         exit

Reads GROQ_API_KEY from the ``.env`` file.
"""

import argparse

from dotenv import load_dotenv

from src.memory.memory_agent import MemoryAgent
from src.memory.schemas import MemoryRecord


def _format_memories(memories: list[MemoryRecord]) -> str:
    """Render a list of MemoryRecord as readable text for the terminal."""
    if not memories:
        return "  - (nenhuma lembrança armazenada)"
    lines = []
    for m in memories:
        topics = f" [{', '.join(m.topics)}]" if m.topics else ""
        lines.append(f"  - {m.memory}{topics}")
    return "\n".join(lines)


def _parse_args() -> argparse.Namespace:
    """Parse the user and session identifiers from the CLI."""
    parser = argparse.ArgumentParser(description="UniBot Memory Agent REPL")
    parser.add_argument("--user", default="aluno-demo", help="user_id (long-term memory owner)")
    parser.add_argument("--session", default="sessao-demo", help="session_id (conversation thread)")
    return parser.parse_args()


def main() -> None:
    """Run an interactive loop against the Memory Agent."""
    load_dotenv()
    args = _parse_args()

    agent = MemoryAgent()
    print(f"Memory Agent — user='{args.user}' session='{args.session}'")
    print("Comandos: /lembrancas, /esquecer, /sair\n")

    while True:
        try:
            message = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not message:
            continue
        if message == "/sair":
            break
        if message == "/lembrancas":
            memories = agent.recall(user_id=args.user)
            print("Lembranças (memória de longo prazo):")
            print(_format_memories(memories))
            continue
        if message == "/esquecer":
            agent.forget(user_id=args.user)
            print("Lembranças apagadas.")
            continue

        reply = agent.chat(message, user_id=args.user, session_id=args.session)
        print(f"UniBot: {reply}")


if __name__ == "__main__":
    main()
