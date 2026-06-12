"""Orchestrator agent for routing questions between quick facts, RAG and search."""

import os

from dotenv import load_dotenv

from app.memory.conversation_memory import ConversationMemory
from app.memory.user_memory import UserMemory
from app.rag.quick_facts import QuickFacts
from app.rag.rag_service import RagService
from app.rag.vector_store import VectorStore
from app.tools.external_search import ExternalSearch


class OrchestratorAgent:
    """Coordinate quick facts, RAG, memory and external fallback."""

    def __init__(self) -> None:
        """Initialize orchestrator dependencies."""
        load_dotenv(dotenv_path=".env")

        vector_db_path = os.getenv("VECTOR_DB_PATH", "data/vector_db")
        top_k = int(os.getenv("RETRIEVAL_TOP_K", "4"))

        vector_store = VectorStore(
            persist_path=vector_db_path,
            collection_name="unipampa_documents",
        )

        self.top_k = top_k
        self.conversation_memory = ConversationMemory()
        self.user_memory = UserMemory()
        self.quick_facts = QuickFacts()
        self.rag_service = RagService(vector_store=vector_store)

    def answer(self, question: str, contact: str = "Geral") -> str:
        """Answer a user question."""
        self._maybe_update_user_memory(question)

        quick_answer = self.quick_facts.find(contact=contact, question=question)

        if quick_answer is not None:
            final_answer = self._format_quick_fact_answer(
                answer=quick_answer.answer,
                source=quick_answer.source,
            )
            self._save_turn(question, final_answer)
            return final_answer

        conversation_context = self.conversation_memory.get_recent_context()
        user_context = self.user_memory.as_context()

        rag_answer = self.rag_service.answer(
            question=question,
            contact=contact,
            conversation_context=conversation_context,
            user_context=user_context,
            top_k=self.top_k,
        )

        if self._should_use_external_search(rag_answer.answer):
            if self._is_internal_question(question, contact):
                final_answer = self._format_corpus_insufficient_answer(contact)
            else:
                final_answer = self._external_fallback(question)
        else:
            final_answer = self._format_rag_answer(rag_answer.answer, rag_answer.sources)

        self._save_turn(question, final_answer)

        return final_answer

    def _save_turn(self, question: str, answer: str) -> None:
        """Save user and assistant messages in session memory."""
        self.conversation_memory.add_user_message(question)
        self.conversation_memory.add_assistant_message(answer)

    def _format_quick_fact_answer(self, answer: str, source: str) -> str:
        """Format quick fact answer."""
        return f"{answer}\n\nFonte: {source}"

    def _should_use_external_search(self, answer: str) -> bool:
        """Decide whether fallback search should be used."""
        negative_signals = [
            "não encontrei informação suficiente",
            "não encontrei trechos relevantes",
            "não está nos documentos",
            "não foi possível responder",
            "não há informação suficiente",
        ]

        normalized_answer = answer.lower()

        return any(signal in normalized_answer for signal in negative_signals)

    def _is_internal_question(self, question: str, contact: str) -> bool:
        """Detect questions that should remain restricted to institutional corpus."""
        normalized_question = question.lower()
        normalized_contact = contact.lower()

        internal_contacts = {
            "engenharia de software",
            "atividades complementares",
            "normas acadêmicas",
            "calendário acadêmico",
        }

        internal_terms = {
            "curso",
            "disciplina",
            "matriz",
            "ppc",
            "carga horária",
            "acg",
            "tcc",
            "estágio",
            "semestre",
            "formar",
            "integralização",
            "matrícula",
            "aproveitamento",
            "trancamento",
        }

        is_internal_contact = normalized_contact in internal_contacts
        has_internal_term = any(term in normalized_question for term in internal_terms)

        return is_internal_contact and has_internal_term

    def _format_corpus_insufficient_answer(self, contact: str) -> str:
        """Return safe answer when corpus does not support an internal question."""
        return (
            "Não encontrei uma resposta suficientemente segura nos documentos carregados "
            f"para o contato {contact}.\n\n"
            "Tenta perguntar com mais detalhes ou usando termos mais específicos, como "
            "duração, carga horária, estágio, ACG, matrícula ou aproveitamento."
        )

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
        """Format RAG answer with compact sources."""
        lines = [answer]

        if sources:
            compact_sources = "; ".join(sources[:2])
            lines.append("")
            lines.append(f"Fonte: {compact_sources}")

        return "\n".join(lines)

    def _maybe_update_user_memory(self, question: str) -> None:
        """Persist simple user profile facts from explicit user statements."""
        normalized = question.lower()

        if "sou estudante de" in normalized or "sou aluna de" in normalized:
            if "engenharia de software" in normalized:
                self.user_memory.update("course", "Engenharia de Software")

        if "campus alegrete" in normalized or "sou de alegrete" in normalized:
            self.user_memory.update("campus", "Alegrete")
