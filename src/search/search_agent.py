"""Search Agent: external-search fallback for the UniBot system.

When the institutional corpus (RAG Agent) does not cover a question, the
orchestrator delegates it to this agent, which queries an external search
backend and returns a structured, source-cited answer that is clearly
labelled as coming from outside the corpus.
"""

from agno.agent import Agent
from agno.models.groq import Groq

from src.search.providers import SearchToolProvider, TavilySearchProvider
from src.search.schemas import SearchResponse

DEFAULT_MODEL_ID = "llama-3.3-70b-versatile"
MAX_SEARCH_ATTEMPTS = 3

SEARCH_AGENT_INSTRUCTIONS = [
    "You retrieve information from external web sources, never from the UNIPAMPA corpus.",
    "Always use the search tool before answering; never answer from prior knowledge alone.",
    "Summarize the results objectively and concisely.",
    "Write the answer in Portuguese (pt-BR).",
    "Fill 'citations' with the title and URL of every source you relied on.",
    "Make it explicit that the information came from an external search, not institutional documents.",
]


class SearchAgent:
    """Answers questions through an external web-search backend.

    The backend is injected as a :class:`SearchToolProvider`, so the agent
    depends on an abstraction rather than a concrete API (Dependency
    Inversion Principle) and new backends can be plugged in without
    changing this class (Open/Closed Principle).
    """

    def __init__(
        self,
        provider: SearchToolProvider | None = None,
        model_id: str = DEFAULT_MODEL_ID,
    ) -> None:
        self._provider = provider or TavilySearchProvider()
        self._agent = self._build_agent(model_id)

    def _build_agent(self, model_id: str) -> Agent:
        """Assemble the underlying Agno agent with the injected provider.

        A separate ``parser_model`` turns the tool-using answer into the
        structured schema: Groq cannot combine JSON mode with tool calling
        in a single request, so parsing happens in a second, tool-free pass.
        """
        return Agent(
            name="Search Agent",
            model=Groq(id=model_id),
            tools=self._provider.get_tools(),
            instructions=SEARCH_AGENT_INSTRUCTIONS,
            output_schema=SearchResponse,
            parser_model=Groq(id=model_id),
        )

    def search(self, question: str) -> SearchResponse:
        """Run an external search and return a structured, sourced answer.

        Retries on transient failures: Groq's Llama models occasionally emit
        a malformed tool call that the API rejects. If every attempt fails,
        a clear fallback response is returned instead of raising.
        """
        for _ in range(MAX_SEARCH_ATTEMPTS):
            result = self._run_once(question)
            if result is not None:
                return result
        return self._fallback_response()

    def _run_once(self, question: str) -> SearchResponse | None:
        """Run a single attempt, returning None on a recoverable failure."""
        try:
            response = self._agent.run(question)
        except Exception:  
            return None
        content = response.content
        return content if isinstance(content, SearchResponse) else None

    @staticmethod
    def _fallback_response() -> SearchResponse:
        """Structured answer used when external search cannot be completed."""
        return SearchResponse(
            answer=(
                "Não consegui completar a busca externa no momento. "
                "Tente novamente ou reformule a pergunta."
            ),
            citations=[],
        )
