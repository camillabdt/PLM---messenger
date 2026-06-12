"""FastAPI backend for Pampa Live Messenger."""

from pydantic import BaseModel
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.agents.orchestrator_agent import OrchestratorAgent


app = FastAPI(
    title="Pampa Live Messenger API",
    description="Backend API for the UNIPAMPA RAG assistant.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = OrchestratorAgent()


class ChatRequest(BaseModel):
    """Request body for chat messages."""

    contact: str
    message: str


class ChatResponse(BaseModel):
    """Response body for chat messages."""

    contact: str
    answer: str


class ProfileRequest(BaseModel):
    """Request body for user profile."""

    user_name: str
    course: str
    campus: str
    status: str = "Disponível"


@app.get("/health")
def health() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/contacts")
def get_contacts() -> dict[str, list[dict[str, str]]]:
    """Return online and offline contacts."""
    return {
        "online": [
            {
                "name": "Engenharia de Software",
                "icon": "💻",
                "description": "PPC, matriz curricular, estágio, TCC e dados do curso.",
            },
            {
                "name": "Calendário Acadêmico",
                "icon": "📅",
                "description": "Datas, matrícula, trancamento e semestre letivo.",
            },
            {
                "name": "Normas Acadêmicas",
                "icon": "📘",
                "description": "Resoluções, regras de graduação e procedimentos.",
            },
            {
                "name": "Atividades Complementares",
                "icon": "⭐",
                "description": "ACG, carga horária, comprovação e grupos.",
            },
        ],
        "offline": [
            {
                "name": "Coordenação ES",
                "icon": "👤",
                "description": "Setor offline. Gera mensagem para encaminhamento.",
            },
            {
                "name": "Secretaria Acadêmica",
                "icon": "📨",
                "description": "Setor offline. Gera mensagem para encaminhamento.",
            },
            {
                "name": "PRAEC",
                "icon": "🏛️",
                "description": "Setor offline. Assistência estudantil.",
            },
            {
                "name": "NUDE",
                "icon": "🧩",
                "description": "Setor offline. Apoio educacional.",
            },
        ],
    }


@app.post("/profile")
def save_profile(profile: ProfileRequest) -> dict[str, str]:
    """Save user profile in long-term memory."""
    orchestrator.user_memory.update("user_name", profile.user_name)
    orchestrator.user_memory.update("course", profile.course)
    orchestrator.user_memory.update("campus", profile.campus)
    orchestrator.user_memory.update("status", profile.status)

    return {"status": "saved"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Answer a user message."""
    answer = orchestrator.answer(
        question=request.message,
        contact=request.contact,
    )

    return ChatResponse(
        contact=request.contact,
        answer=answer,
    )
