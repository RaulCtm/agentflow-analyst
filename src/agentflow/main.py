"""
AgentFlow Analyst — Entry Point
================================

FastAPI app principal.
Sirve tanto la API como el frontend HTML estático.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from agentflow.api.routes import router
from agentflow.config import settings
import logging
import os

# Configurar logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S"
)

logger = logging.getLogger(__name__)

# ================================================
# FASTAPI APP
# ================================================

app = FastAPI(
    title="AgentFlow Analyst",
    description="""
    🤖 AI Research Agent construido con LangChain + LangGraph

    Demo para Bootcamp de IA. Demuestra:
    - LangChain LCEL chains
    - LangGraph StateGraph con nodos condicionales
    - Tools (DuckDuckGo search, calculator)
    - Memoria conversacional por sesión
    - FastAPI + Docker + uv
    """,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS (permite llamadas desde el frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: lista específica de dominios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas de la API
app.include_router(router, prefix="/api", tags=["agent"])


# ================================================
# SERVIR FRONTEND
# ================================================

frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")

@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Sirve el frontend HTML en la raíz."""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "AgentFlow Analyst API. Visita /docs para la documentación."}


# ================================================
# STARTUP / SHUTDOWN
# ================================================

@app.on_event("startup")
async def startup_event():
    logger.info("🚀 AgentFlow Analyst arrancando...")
    logger.info(f"   Modelo: {settings.GROQ_MODEL}")
    logger.info(f"   Modo demo: {settings.DEMO_MODE}")
    logger.info(f"   Debug: {settings.DEBUG}")
    logger.info("✅ Listo en http://localhost:8000")
    logger.info("📖 Docs en http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 AgentFlow Analyst apagándose...")
