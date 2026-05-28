# 🤖 AgentFlow Analyst

> **Demo para Bootcamp de IA** · Agente de análisis construido con LangChain + LangGraph

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python)](https://python.org)
[![LangChain](https://img.shields.io/badge/LangChain-0.3-green?style=flat-square)](https://langchain.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2-purple?style=flat-square)](https://langchain-ai.github.io/langgraph/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/Docker-ready-blue?style=flat-square&logo=docker)](https://docker.com)
[![uv](https://img.shields.io/badge/uv-package%20manager-orange?style=flat-square)](https://docs.astral.sh/uv/)

---

## ¿Qué es AgentFlow Analyst?

Un agente de investigación y análisis que demuestra las capacidades de **LangChain** y **LangGraph** en un proyecto real:

- 🔀 **LangGraph StateGraph** con 4 nodos y edges condicionales
- 🔗 **LangChain LCEL** para chains de formateo
- 🔍 **Búsqueda web real** con DuckDuckGo (sin API key adicional)
- 🧠 **Memoria conversacional** por sesión
- ⚡ **FastAPI** con documentación automática
- 📦 **Docker + docker-compose** para reproducibilidad total
- 🚀 **uv** para gestión moderna de dependencias

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────┐
│              Frontend (HTML/JS)              │
└─────────────────┬───────────────────────────┘
                  │ HTTP POST /api/query
┌─────────────────▼───────────────────────────┐
│              FastAPI App                     │
│         (agentflow/main.py)                  │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│           AnalystAgent                       │
│    (orquesta memoria + grafo)                │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│         LangGraph StateGraph                 │
│                                              │
│  [router] ──────────────────► [responder]   │
│     │                               ▲        │
│     └──► [researcher] ► [analyst] ──┘        │
│                                              │
│  Estado compartido: AgentState               │
│  Tools: 🔍 DuckDuckGo · 🧮 Calculator       │
└─────────────────────────────────────────────┘
```

### Flujo del agente

1. El usuario envía una pregunta al frontend
2. FastAPI recibe y valida con Pydantic
3. El agente recupera la memoria de la sesión
4. El **nodo router** decide: ¿necesita buscar o puede responder directamente?
5. Si necesita buscar → **researcher** ejecuta la tool DuckDuckGo
6. **analyst** procesa y resume los resultados
7. **responder** genera la respuesta final
8. La respuesta se guarda en memoria y se devuelve al frontend

---

## 📁 Estructura del proyecto

```
agentflow-analyst/
├── 📄 README.md
├── 📄 pyproject.toml          # Dependencias gestionadas con uv
├── 📄 .env.example            # Variables de entorno de ejemplo
├── 📄 .gitignore
├── 📄 Dockerfile              # Imagen optimizada con uv
├── 📄 docker-compose.yml      # Stack completo
├── 📄 Makefile                # Comandos útiles
├── 📁 src/agentflow/
│   ├── 📄 main.py             # FastAPI entry point
│   ├── 📄 config.py           # Configuración centralizada
│   ├── 📁 agents/
│   │   └── analyst_agent.py   # Orquestador principal
│   ├── 📁 graphs/
│   │   └── analysis_graph.py  # StateGraph LangGraph ⭐
│   ├── 📁 tools/
│   │   ├── search_tool.py     # Tool DuckDuckGo
│   │   └── calculator_tool.py # Tool calculadora
│   ├── 📁 memory/
│   │   └── store.py           # Memoria conversacional
│   ├── 📁 chains/
│   │   └── simple_chain.py    # Chain LCEL de ejemplo
│   └── 📁 api/
│       └── routes.py          # Endpoints FastAPI
└── 📁 frontend/
    └── index.html             # UI de chat
```

---

## 🚀 Inicio rápido

### Prerrequisitos

- [Docker Desktop](https://docker.com/products/docker-desktop) instalado y corriendo
- Una [API key de OpenAI](https://platform.openai.com/api-keys)

### Con Docker (recomendado)

```bash
# 1. Clonar el repo
git clone https://github.com/[tuusuario]/agentflow-analyst
cd agentflow-analyst

# 2. Configurar variables de entorno
cp .env.example .env
# Edita .env y añade tu OPENAI_API_KEY

# 3. Levantar todo el stack
docker-compose up --build

# 4. Abrir en el navegador
open http://localhost:8000
```

### Sin Docker (desarrollo local)

```bash
# 1. Instalar uv (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh
# En Windows: powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 2. Instalar dependencias (segundos, no minutos)
uv sync

# 3. Configurar .env
cp .env.example .env
# Añade tu OPENAI_API_KEY

# 4. Arrancar
uv run uvicorn agentflow.main:app --reload --port 8000
```

### Comandos make disponibles

```bash
make help          # Ver todos los comandos disponibles
make setup         # Setup inicial completo
make run           # Ejecutar en desarrollo (sin Docker)
make docker-up     # Levantar con Docker
make docker-logs   # Ver logs en tiempo real
make docker-down   # Parar el stack
make demo-check    # Checklist pre-demo
make clean         # Limpiar archivos temporales
```

---

## ⚙️ Configuración

Edita el fichero `.env` (nunca lo subas a Git):

```env
# Obligatorio
OPENAI_API_KEY=sk-tu-api-key-aqui

# Opcional (valores por defecto)
OPENAI_MODEL=gpt-4o-mini
MAX_SEARCH_RESULTS=3
MAX_MEMORY_MESSAGES=10
AGENT_VERBOSE=true
DEBUG=true
```

> **Nota:** Si no tienes API key, la app funciona en **modo demo** con respuestas pre-configuradas. Perfecta para probar la arquitectura sin coste.

---

## 📡 API Endpoints

Una vez levantada la app, la documentación interactiva está en:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET`  | `/api/health` | Estado de la app |
| `POST` | `/api/query`  | Enviar consulta al agente |
| `DELETE` | `/api/session/{id}` | Limpiar memoria de sesión |
| `GET`  | `/api/sessions` | Listar sesiones activas |

### Ejemplo de llamada

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "¿Cuáles son las últimas novedades de LangGraph?",
    "session_id": "mi-sesion-123"
  }'
```

Respuesta:
```json
{
  "answer": "LangGraph en 2025 ha introducido...",
  "steps_taken": [
    "Router: Búsqueda necesaria",
    "Researcher: búsqueda completada",
    "Analyst: análisis completado",
    "Responder: respuesta generada"
  ],
  "session_id": "mi-sesion-123",
  "used_search": true
}
```

---

## 🧪 Conceptos demostrados

### LangChain LCEL (chains/simple_chain.py)
```python
# El pipe operator | conecta los componentes
chain = prompt | llm | parser
result = await chain.ainvoke({"question": "..."})
```

### LangGraph StateGraph (graphs/analysis_graph.py)
```python
graph = StateGraph(AgentState)
graph.add_node("router", router_node)
graph.add_node("researcher", researcher_node)
graph.add_conditional_edges("router", should_search, {...})
compiled = graph.compile()
```

### LangChain Tools (tools/search_tool.py)
```python
@tool
def search_web(query: str) -> str:
    """Busca información actualizada en internet."""
    # El LLM lee el docstring y decide cuándo usarla
    ...
```

---

## 🔭 Extensiones sugeridas

Una vez dominada la demo, puedes extender el proyecto:

- [ ] **RAG:** Añadir Chroma o FAISS para búsqueda sobre documentos propios
- [ ] **Streaming:** Server-Sent Events para respuestas en tiempo real
- [ ] **Persistencia:** Migrar memoria a Redis o PostgreSQL
- [ ] **Multi-agente:** Agentes especializados con CrewAI
- [ ] **Visualización:** Mostrar el grafo LangGraph en tiempo real en el frontend
- [ ] **Auth:** JWT tokens para la API
- [ ] **Monitoring:** Integrar LangSmith para trazabilidad de llamadas

---

## 🛠️ Tech Stack

| Tecnología | Versión | Rol |
|-----------|---------|-----|
| Python | 3.11+ | Lenguaje base |
| LangChain | 0.3.x | Framework LLM |
| LangGraph | 0.2.x | Workflows con estado |
| FastAPI | 0.115.x | API REST |
| Pydantic | 2.x | Validación de datos |
| DuckDuckGo Search | 6.x | Búsqueda web sin API key |
| uvicorn | 0.32.x | ASGI server |
| uv | latest | Gestión de dependencias |
| Docker | 24+ | Containerización |

---

## 📚 Recursos para aprender más

- [LangChain Docs](https://python.langchain.com)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [LangChain Academy](https://academy.langchain.com) — cursos gratuitos
- [uv Docs](https://docs.astral.sh/uv/)
- [FastAPI Docs](https://fastapi.tiangolo.com)

---

## 📄 Licencia

MIT — Úsalo libremente para aprender, experimentar y construir.

---

*Construido con ❤️ para el Bootcamp de IA · 2025*
