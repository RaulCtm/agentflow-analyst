# =============================================
# AgentFlow Analyst — Dockerfile
# Optimizado para demos y producción
# =============================================

FROM python:3.11-slim

# Variables de build
WORKDIR /app

# Instalar uv (el gestor moderno de paquetes)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Configurar uv para no crear virtualenv (ya estamos en contenedor)
ENV UV_SYSTEM_PYTHON=1
ENV UV_NO_CACHE=1

# Copiar archivos de dependencias primero (cache de Docker)
COPY pyproject.toml .
COPY README.md .

# Instalar dependencias (esta capa se cachea si pyproject.toml no cambia)
RUN uv sync --no-dev

# Copiar el código fuente
COPY src/ ./src/
COPY frontend/ ./frontend/

# Puerto de la app
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

# Arrancar la app
CMD ["uv", "run", "uvicorn", "agentflow.main:app", "--host", "0.0.0.0", "--port", "8000"]
