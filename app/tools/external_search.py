"""External search fallback using Tavily."""

import os
from typing import Any

from dotenv import load_dotenv
from tavily import TavilyClient


class ExternalSearch:
    """Search external web sources using Tavily."""

    def __init__(self) -> None:
        """Initialize Tavily client."""
        load_dotenv(dotenv_path=".env")
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError("TAVILY_API_KEY is not configured in .env.")

        self.client = TavilyClient(api_key=api_key)

    def search(self, query: str, max_results: int = 3) -> dict[str, Any]:
        """Search the web and return Tavily results."""
        return self.client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=True,
        )

    def format_response(self, query: str) -> str:
        """Return a formatted external answer with sources."""
        result = self.search(
            query=f"site:unipampa.edu.br {query}",
            max_results=3,
        )

        answer = result.get("answer") or "Não foi encontrada uma resposta direta."
        sources = result.get("results", [])

        lines = [
            "Não encontrei uma resposta suficientemente segura no corpus institucional carregado.",
            "A resposta abaixo foi obtida por busca externa, priorizando fontes da UNIPAMPA.",
            "",
            answer,
            "",
            "Fontes externas consultadas:",
        ]

        for source in sources:
            title = source.get("title", "Fonte sem título")
            url = source.get("url", "")
            lines.append(f"- {title}: {url}")

        return "\n".join(lines)
