"""RAG service for answering questions with institutional document sources."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from groq import Groq

from app.rag.vector_store import VectorStore


DEFAULT_MODEL_ID = "llama-3.3-70b-versatile"


@dataclass
class RagAnswer:
    """Answer generated from institutional corpus."""

    answer: str
    sources: list[str]
    confidence_score: float
    used_corpus: bool


class RagService:
    """Retrieve institutional chunks and generate grounded answers."""

    def __init__(
        self,
        vector_store: VectorStore,
        model_id: str = DEFAULT_MODEL_ID,
    ) -> None:
        """Initialize RAG service."""
        load_dotenv(dotenv_path=".env")
        self.vector_store = vector_store
        self.model_id = model_id
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    def answer(
        self,
        question: str,
        conversation_context: str = "",
        user_context: str = "",
        top_k: int = 4,
    ) -> RagAnswer:
        """Answer a question using retrieved institutional documents."""
        matches = self.vector_store.query(question=question, top_k=top_k)

        if not matches:
            return RagAnswer(
                answer="Não encontrei trechos relevantes no corpus institucional.",
                sources=[],
                confidence_score=0.0,
                used_corpus=False,
            )

        context = self._build_context(matches)
        prompt = self._build_prompt(
            question=question,
            context=context,
            conversation_context=conversation_context,
            user_context=user_context,
        )

        response = self.client.chat.completions.create(
            model=self.model_id,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você é um assistente acadêmico da UNIPAMPA. "
                        "Responda somente com base nos trechos fornecidos. "
                        "Se a resposta não estiver nos trechos, diga que não encontrou "
                        "informação suficiente no corpus. Escreva em português do Brasil."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )

        answer = response.choices[0].message.content or ""
        sources = self._build_sources(matches)
        confidence_score = float(matches[0].get("score", 0.0))

        return RagAnswer(
            answer=answer.strip(),
            sources=sources,
            confidence_score=confidence_score,
            used_corpus=True,
        )

    def _build_context(self, matches: list[dict[str, str | float]]) -> str:
        """Build textual context from retrieved chunks."""
        blocks = []

        for index, match in enumerate(matches, start=1):
            blocks.append(
                "\n".join(
                    [
                        f"[Trecho {index}]",
                        f"Fonte: {match['source']}",
                        f"Página: {match['page']}",
                        f"Texto: {match['text']}",
                    ]
                )
            )

        return "\n\n".join(blocks)

    def _build_sources(self, matches: list[dict[str, str | float]]) -> list[str]:
        """Build readable source list."""
        sources = []

        for match in matches:
            source = f"{match['source']}, página {match['page']}"

            if source not in sources:
                sources.append(source)

        return sources

    def _build_prompt(
        self,
        question: str,
        context: str,
        conversation_context: str,
        user_context: str,
    ) -> str:
        """Build the generation prompt."""
        return f"""
Pergunta do usuário:
{question}

Memória de conversa:
{conversation_context or "Sem histórico anterior relevante."}

Memória de longo prazo do usuário:
{user_context or "Sem preferências salvas."}

Trechos recuperados do corpus institucional:
{context}

Instruções:
1. Responda de forma clara e objetiva.
2. Use apenas os trechos recuperados.
3. Não invente informação.
4. Quando possível, mencione o documento e a página usados.
5. Se os trechos não responderem à pergunta, diga que não encontrou informação suficiente no corpus.
"""
