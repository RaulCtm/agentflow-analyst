"""
AgentFlow Analyst — Rutas de la API
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from agentflow.agents.analyst_agent import analyst_agent
from agentflow.memory.store import conversation_store
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


class QueryRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=10000,   # FIX: era 1000, petaba con textos largos pegados
        description="La pregunta o consulta para el agente",
        example="¿Cuáles son las últimas novedades de LangGraph?"
    )
    session_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="ID de sesión para mantener memoria."
    )


class QueryResponse(BaseModel):
    answer:      str
    steps_taken: list[str]
    session_id:  str
    used_search: bool


class HealthResponse(BaseModel):
    status:          str
    demo_mode:       bool
    active_sessions: int


class ClearResponse(BaseModel):
    message:    str
    session_id: str


@router.get("/health", response_model=HealthResponse)
async def health_check():
    from agentflow.config import settings
    return HealthResponse(
        status="ok",
        demo_mode=settings.DEMO_MODE,
        active_sessions=conversation_store.session_count()
    )


@router.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    try:
        logger.info(f"📨 POST /query — sesión: {request.session_id[:8]}...")
        result = await analyst_agent.run(
            query=request.query,
            session_id=request.session_id
        )
        return QueryResponse(**result)
    except Exception as e:
        logger.error(f"❌ Error en /query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/{session_id}", response_model=ClearResponse)
async def clear_session(session_id: str):
    conversation_store.clear_session(session_id)
    return ClearResponse(message="Sesión limpiada", session_id=session_id)


@router.get("/sessions")
async def list_sessions():
    return {
        "active_sessions": conversation_store.get_all_sessions(),
        "count": conversation_store.session_count()
    }
