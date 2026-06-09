"""Orchestrator agent for routing questions between RAG, memory and search."""

import os

from dotenv import load_dotenv

from app.memory.conversation_memory import ConversationMemory
from app.memory.user_memory import UserMemory
from app.rag.rag_service import RagService
from app.rag.vector_store import VectorStore
from app.tools.external_search import ExternalSearch


class OrchestratorAgent:
    """Coordinate RAG, memory and external fallback."""

    def __init__(self) -> None:
        """Initialize orchestrator dependencies."""
        load_dotenv(dotenv_path=".env")

        vector_db_path = os.getenv("VECTOR_DB_PATH", "data/vector_db")
        top_k = int(os.getenv("RETRIEVAL_TOP_K", "4"))
        fallback_threshold = float(os.getenv("FALLBACK_THRESHOLD", "0.65"))

        vector_store = VectorStore(
            persist_path=vector_db_path,
            collection_name="unipampa_documents",
        )

        self.top_k = top_k
        self.fallback_threshold = fallback_threshold
        self.conversation_memory = ConversationMemory()
        self.user_memory = UserMemory()
        self.rag_service = RagService(vector_store=vector_store)

    def answer(self, question: str, contact: str = "Geral") -> str:
        """Answer a user question by using RAG or external fallback."""
        self._maybe_update_user_memory(question)

        conversation_context = self.conversation_memory.get_recent_context()
        user_context = self.user_memory.as_context()

        rag_answer = self.rag_service.answer(
            question=f"[Contato selecionado: {contact}] {question}",
            conversation_context=conversation_context,
            user_context=user_context,
            top_k=self.top_k,
        )

        if self._should_use_external_search(rag_answer.answer):
            final_answer = self._external_fallback(question)
        else:
            final_answer = self._format_rag_answer(rag_answer.answer, rag_answer.sources)

        self.conversation_memory.add_user_message(question)
        self.conversation_memory.add_assistant_message(final_answer)

        return final_answer

    def _should_use_external_search(self, answer: str) -> bool:
        """Decide whether fallback search should be used."""
        negative_signals = [
            "não encontrei informação suficiente",
            "não encontrei trechos relevantes",
            "não está nos trechos",
            "não foi possível responder",
        ]

        normalized_answer = answer.lower()

        return any(signal in normalized_answer for signal in negative_signals)

    def _external_fallback(self, question: str) -> str:
        """Run external search when corpus is insufficient."""
        try:
            search = ExternalSearch()
            return search.format_response(question)
        except Exception as error:
            return (
                "Não encontrei informação suficiente no corpus institucional e "
                "também não consegui executar a busca externa no momento.\n\n"
                f"Detalhe técnico: {error}"
            )

    def _format_rag_answer(self, answer: str, sources: list[str]) -> str:
        """Format RAG answer with sources."""
        lines = [answer]

        if sources:
            lines.append("")
            lines.append("Fontes consultadas:")

            for source in sources:
                lines.append(f"- {source}")

        return "\n".join(lines)

    def _maybe_update_user_memory(self, question: str) -> None:
        """Persist simple user profile facts from explicit user statements."""
        normalized = question.lower()

        if "sou estudante de" in normalized or "sou aluna de" in normalized:
            if "engenharia de software" in normalized:
                self.user_memory.update("course", "Engenharia de Software")

        if "campus alegrete" in normalized or "sou de alegrete" in normalized:
            self.user_memory.update("campus", "Alegrete")
