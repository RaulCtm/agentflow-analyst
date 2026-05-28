# 🎬 SCRIPT DEMO EN VIVO — AgentFlow Analyst
## Guion exacto para los 12 minutos de demo

> Imprime esto o tenlo en una segunda pantalla.
> Sigue el orden estrictamente la primera vez.

---

## ⏱️ TIMELINE

| Tiempo | Fase | Acción |
|--------|------|--------|
| 0:00 | Apertura | Mostrar repo y estructura |
| 2:00 | Código | Explicar el grafo LangGraph |
| 5:00 | Demo viva | Primera pregunta al agente |
| 8:00 | Demo viva | Segunda pregunta (memoria) |
| 10:30 | Cierre demo | Mostrar logs + arquitectura |
| 12:00 | Volver slides | Slide post-demo |

---

## PREPARACIÓN (30 min antes)

```bash
# Terminal 1: Stack corriendo
docker-compose up

# Terminal 2: Logs en tiempo real (esto es lo que muestra la magia)
docker-compose logs -f agentflow

# Navegador: frontend abierto
open http://localhost:8000

# Editor: archivos ya abiertos en estas tabs:
# 1. src/agentflow/graphs/analysis_graph.py
# 2. src/agentflow/tools/search_tool.py
# 3. docker-compose.yml
```

**Checklist final:**
- [ ] Docker corriendo (`docker ps` — ver el contenedor activo)
- [ ] `http://localhost:8000` carga el frontend
- [ ] Terminal con logs visible
- [ ] Editor con los 3 archivos en tabs
- [ ] `.env` con API key válida
- [ ] Notificaciones del portátil silenciadas
- [ ] `make demo-check` da todo OK

---

## FASE 1 — ESTRUCTURA DEL REPO (2 min)

### Lo que haces
Abrir terminal. Mostrar el árbol del proyecto.

```bash
# Comando a ejecutar en terminal
tree -L 3 src/
```

### Lo que dices
*"Vamos a empezar por la estructura. Mirad cómo está organizado. Todo separado por responsabilidad: agents, graphs, tools, memory, chains, api. Cada carpeta tiene una función clara."*

*"Lo primero que notáis: no hay `requirements.txt`. En su lugar tenemos `pyproject.toml` gestionado por uv."*

```bash
# Mostrar el pyproject.toml brevemente
cat pyproject.toml
```

*"Y para instalar todo esto desde cero: `uv sync`. Eso es todo. En segundos, no en minutos."*

```bash
# Si quieres impresionar: mostrar el tiempo
time uv sync
```

*"Y el stack completo levanta con:"*

```bash
docker-compose up
# (ya está corriendo, pero mostrar el comando)
```

---

## FASE 2 — EL CÓDIGO CLAVE (3 min)

### Abrir analysis_graph.py en el editor

### Lo que dices
*"Ahora lo más importante. El corazón de la demo. El grafo LangGraph."*

**Señalar el Estado (línea ~30):**
```python
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], "add_messages"]
    query: str
    needs_search: bool
    search_results: str
    steps_taken: List[str]
    final_answer: str
```
*"Este es el Estado. Es lo que circula por todo el grafo. Como un documento compartido que todos los nodos pueden leer y modificar."*

**Señalar la construcción del grafo (línea ~150):**
```python
graph = StateGraph(AgentState)
graph.add_node("router", router_node)
graph.add_node("researcher", researcher_node)
graph.add_node("analyst", analyst_node)
graph.add_node("responder", responder_node)
graph.add_conditional_edges("router", should_search, {...})
```
*"Aquí construimos el grafo. Añadimos los nodos, que son funciones Python normales. Y este `add_conditional_edges` es la magia: el edge del router es condicional. Dependiendo de si necesita buscar o no, va por un camino diferente."*

**Señalar una tool (abrir search_tool.py):**
```python
@tool
def search_web(query: str) -> str:
    """Busca información actualizada en internet usando DuckDuckGo."""
    ...
```
*"Y una tool es simplemente una función Python con el decorator `@tool`. El LLM lee el docstring —esta descripción— y sabe cuándo y cómo usarla. Eso es todo."*

---

## FASE 3 — DEMO INTERACTIVA (5 min)

### Ir al navegador con el frontend abierto

### PREGUNTA 1 — Que necesite búsqueda web

**Escribir en el chat:**
```
¿Cuáles son las novedades más importantes de LangGraph en 2025?
```

**Mientras el agente procesa, decir:**
*"Mirad el sidebar de la izquierda. Veis cómo se activan los pasos: el router está decidiendo que sí necesita buscar. Ahora el researcher está ejecutando la tool de DuckDuckGo."*

*"Y aquí en el terminal..."*
→ Cambiar a la terminal con logs

*"Ven el log: '🔍 Buscando: LangGraph 2025 novedades'. El agente está ejecutando una búsqueda real en DuckDuckGo. Sin API key adicional, sin coste extra."*

*"Ahora el analyst está procesando los resultados. Y el responder está generando la respuesta final."*

→ Volver al navegador cuando llegue la respuesta

*"Veis el badge verde: 'Búsqueda web realizada'. El agente encontró información real y la procesó. Esto no es texto inventado por el LLM. Es información buscada, analizada y sintetizada."*

---

### PREGUNTA 2 — Que muestre la memoria

**Escribir en el chat (misma sesión):**
```
¿Puedes hacer un resumen de los 3 puntos más importantes de lo que acabas de decir?
```

**Mientras procesa, decir:**
*"Esta pregunta no especifica de qué. Solo dice 'lo que acabas de decir'. Si el agente no tuviera memoria, no sabría de qué hablar."*

→ Cuando responda:

*"Pero tiene memoria. Recordó el contexto de la pregunta anterior y ha generado el resumen. Esto es la memoria conversacional en LangGraph."*

---

### PREGUNTA 3 (opcional, si hay tiempo) — Tool de calculadora

**Escribir:**
```
¿Cuánto es 2 elevado a la 32?
```

**Decir:**
*"Esta vez el router va a decidir que NO necesita buscar. Es un cálculo. Va a usar la tool de calculadora directamente. Veis que el researcher no se activa."*

→ Mostrar respuesta

*"4.294.967.296. Exacto. El agente eligió la tool correcta para la pregunta correcta. Sin que nadie le dijera cuál usar."*

---

## FASE 4 — MOSTRAR LOGS (1.5 min)

### Ir a la terminal con docker-compose logs

**Decir:**
*"Si miramos los logs de Docker, vemos el flujo completo. Cada paso del agente está logueado. El router tomó su decisión aquí. La tool se ejecutó aquí. La respuesta se generó aquí. En producción podríais enviar estos logs a DataDog, CloudWatch, lo que queráis."*

*"Y todo esto corre dentro de Docker. Si le paso este repo a cualquier persona del equipo, con `docker-compose up` tienen exactamente este mismo entorno. Misma versión de Python, mismas dependencias, mismo comportamiento."*

---

## CIERRE DEMO (30s)

*"Eso es AgentFlow Analyst. LangChain para las chains. LangGraph para el workflow del agente. Tools reales. Memoria conversacional. FastAPI. Docker. uv. Un proyecto completo, en producción, que podéis clonar ahora mismo."*

*"Volvamos a las slides un momento para ver la arquitectura con lo que acabáis de ver."*

→ Volver a la slide 18 (post-demo review)

---

## 🆘 PLAN B — Si algo falla

### Si el LLM no responde (API issue)
*"Interesante, parece que la API tiene latencia ahora mismo. Voy a cambiar al modo demo para que veáis la arquitectura igualmente."*

```bash
# En .env, cambiar o comentar OPENAI_API_KEY
# La app activa modo demo automáticamente
docker-compose restart agentflow
```

### Si Docker no levanta
```bash
# Resetear y reconstruir
docker-compose down
docker-compose up --build

# Si sigue fallando: modo local sin Docker
uv run uvicorn agentflow.main:app --reload --port 8000
```

### Si DuckDuckGo falla (rate limiting)
La app captura el error y devuelve un mensaje claro. El agente no explota.
Decir: *"DuckDuckGo a veces limita requests en demos. En producción usaríais la API de Tavily o SerpAPI con rate limiting controlado."*

### Si todo falla (nuclear option)
Tener guardado en `scripts/planb_responses.md` las respuestas pre-generadas.
Mostrar el código en el editor y explicar sin demo en vivo.
*"La demo tiene algún problema de red. Vamos a recorrer el código directamente, que es igual de útil."*

---

## 📝 PREGUNTAS FRECUENTES DURANTE LA DEMO

**"¿Cuánto cuesta cada query?"**
*"Con gpt-4o-mini, aproximadamente 0.0001-0.0003 dólares por query. Esta demo entera nos ha costado menos de un céntimo."*

**"¿Se puede usar con otros LLMs?"**
*"Sí. LangChain tiene integración con Anthropic Claude, Google Gemini, Mistral, modelos locales con Ollama. Solo cambias el init del LLM. El grafo y todo lo demás queda igual."*

**"¿La memoria persiste si reinicio Docker?"**
*"En esta demo no, es in-memory. Para persistencia real añadiríais Redis como backend de la memoria. El README tiene las instrucciones."*

**"¿Qué es el session_id?"**
*"Un identificador único por conversación. Te permite tener múltiples chats simultáneos con memoria independiente. Como las conversaciones de ChatGPT, pero bajo tu control."*
