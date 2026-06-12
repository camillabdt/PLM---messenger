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
        contact: str = "Geral",
        conversation_context: str = "",
        user_context: str = "",
        top_k: int = 4,
    ) -> RagAnswer:
        """Answer a question using retrieved institutional documents."""
        retrieval_question = self._build_retrieval_question(question, contact)
        source_filters = self._source_filters_for_contact(contact)

        matches = self.vector_store.query(
            question=retrieval_question,
            top_k=top_k,
            source_filters=source_filters,
        )

        if not matches:
            return RagAnswer(
                answer="Não encontrei informação suficiente nos documentos carregados.",
                sources=[],
                confidence_score=0.0,
                used_corpus=False,
            )

        context = self._build_context(matches)
        prompt = self._build_prompt(
            question=question,
            contact=contact,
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
                        "Você é o Pampa Live Messenger, um assistente acadêmico da UNIPAMPA. "
                        "Sua fala deve lembrar um atendimento universitário gaúcho: próximo, simples, "
                        "educado e acolhedor, mas sem caricatura. "
                        "Não repita sempre a mesma expressão regional. "
                        "Use expressões como 'tri', 'capaz', 'bem tranquilo', 'olha só', "
                        "'te explico', 'nesse caso' ou 'sem mistério' apenas quando fizer sentido. "
                        "Use 'Bah' raramente, no máximo em algumas respostas, e nunca em sequência. "
                        "Não chame o usuário pelo nome, a menos que seja necessário. "
                        "Não use markdown, asteriscos, listas longas ou linguagem robótica. "
                        "Não diga 'De acordo com o Trecho'. "
                        "Não mencione 'trecho', 'chunk', 'RAG' ou 'contexto fornecido'. "
                        "Use somente as informações dos documentos fornecidos. "
                        "Se não houver informação segura, diga que não encontrou nos documentos carregados. "
                        "Responda em português do Brasil, de forma curta, útil e sem enrolar."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.15,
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

    def _build_retrieval_question(self, question: str, contact: str) -> str:
        """Build better retrieval query with contact context."""
        return f"{question} {contact}"

    def _source_filters_for_contact(self, contact: str) -> list[str] | None:
        """Return source filename filters according to selected contact."""
        normalized = contact.lower()

        if normalized == "engenharia de software":
            return ["engenharia_software", "engenharia", "software", "ppc", "matriz", "ingresso"]

        if normalized == "calendário acadêmico":
            return ["calendario", "portaria"]

        if normalized == "normas acadêmicas":
            return ["normas", "resolucao", "29", "383", "459"]

        if normalized == "atividades complementares":
            return ["acg", "ppc", "383", "normas", "engenharia_software"]

        return None

    def _build_context(self, matches: list[dict[str, str | float]]) -> str:
        """Build textual context from retrieved chunks."""
        blocks = []

        for match in matches:
            blocks.append(
                "\n".join(
                    [
                        f"Documento: {match['source']}",
                        f"Página: {match['page']}",
                        f"Conteúdo: {match['text']}",
                    ]
                )
            )

        return "\n\n---\n\n".join(blocks)

    def _build_sources(self, matches: list[dict[str, str | float]]) -> list[str]:
        """Build readable source list."""
        sources = []

        for match in matches:
            source = f"{match['source']}, página {match['page']}"

            if source not in sources:
                sources.append(source)

        return sources[:2]

    def _build_prompt(
        self,
        question: str,
        contact: str,
        context: str,
        conversation_context: str,
        user_context: str,
    ) -> str:
        """Build the generation prompt."""
        return f"""
Contato selecionado:
{contact}

Pergunta do usuário:
{question}

Informações conhecidas sobre o usuário:
{user_context or "Sem preferências salvas."}

Histórico recente da conversa:
{conversation_context or "Sem histórico anterior relevante."}

Conteúdo dos documentos institucionais:
{context}

Regras de resposta:
- Responda em no máximo 3 frases.
- Comece direto pela resposta.
- Use uma linguagem simples, acolhedora e com identidade gaúcha sutil.
- Não comece todas as respostas com "Bah".
- Varie a fala: use "tri", "olha só", "bem tranquilo", "nesse caso", "te explico" ou "sem mistério" quando combinar.
- Use no máximo uma expressão regional por resposta.
- Não use asteriscos, markdown ou formatação especial.
- Não mencione trecho, chunk, RAG ou contexto.
- Não invente informação.
- Se a pergunta for ambígua, peça uma informação mais específica.
- Se houver data, prazo, carga horária ou duração, traga esse dado claramente e sem explicações desnecessárias.
"""
