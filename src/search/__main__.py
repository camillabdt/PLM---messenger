"""Standalone runner for the Search Agent.

Lets the agent be tested in isolation from the rest of the UniBot system:

    uv run python -m src.search "Qual o telefone da reitoria da UNIPAMPA?"

Reads GROQ_API_KEY and TAVILY_API_KEY from the ``.env`` file.
"""

import sys

from dotenv import load_dotenv
from src.search.search_agent import SearchAgent


def _format_response(response) -> str:
    """Render a SearchResponse as readable text for the terminal."""
    lines = [response.answer, "", "Fontes (busca externa):"]
    if response.citations:
        lines += [f"  - {c.title}: {c.url}" for c in response.citations]
    else:
        lines.append("  - (nenhuma citação retornada)")
    return "\n".join(lines)


def main() -> None:
    """Read a question from the CLI args and print the agent's answer."""
    load_dotenv()
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Uso: python -m src.search "sua pergunta aqui"')
        raise SystemExit(1)

    agent = SearchAgent()
    response = agent.search(question)
    print(_format_response(response))


if __name__ == "__main__":
    main()
