"""
AgentFlow Analyst — Grafo Principal LangGraph v3
=================================================
"""

from typing import TypedDict, Annotated, List, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from agentflow.tools import search_web, calculate
from agentflow.config import settings
import logging

logger = logging.getLogger(__name__)


# ================================================
# 1. ESTADO
# ================================================

class AgentState(TypedDict):
    messages:       Annotated[List[BaseMessage], "add_messages"]
    query:          str
    needs_search:   bool
    search_results: str
    steps_taken:    List[str]
    final_answer:   str


# ================================================
# 2. LLM
# ================================================

def get_llm(temperature: float = 0.7) -> ChatGroq:
    return ChatGroq(
        model=settings.GROQ_MODEL,
        temperature=temperature,
        api_key=settings.GROQ_API_KEY,
    )


# ================================================
# 3. NODOS
# ================================================

async def router_node(state: AgentState) -> dict:
    """Decide si la pregunta necesita búsqueda web o respuesta directa."""
    logger.info("🔀 Router: analizando consulta...")

    llm = get_llm(temperature=0.0)

    response = await llm.ainvoke([
        SystemMessage(content=(
            "Eres un router. Analiza la pregunta y decide si necesitas "
            "buscar información actualizada en internet.\n"
            "Responde ÚNICAMENTE con una palabra:\n"
            "- BUSCAR    → si la pregunta requiere información reciente, noticias o datos externos\n"
            "- RESPONDER → si puedes responder con tu conocimiento base (conceptos, cálculos, explicaciones)\n"
            "Solo la palabra. Nada más."
        )),
        HumanMessage(content=f"Pregunta: {state['query']}")
    ])

    decision = response.content.strip().upper()
    needs_search = "BUSCAR" in decision
    logger.info(f"🔀 Router → {'BUSCAR' if needs_search else 'RESPONDER'}")

    return {
        "needs_search": needs_search,
        "steps_taken": state.get("steps_taken", []) + [
            f"Router: {'Búsqueda necesaria' if needs_search else 'Respuesta directa'}"
        ]
    }


async def researcher_node(state: AgentState) -> dict:
    """
    Genera una query de búsqueda óptima y ejecuta la tool directamente.
    NO usa bind_tools (incompatible con Groq/LLaMA).
    """
    logger.info("🔍 Researcher: generando query de búsqueda...")

    llm = get_llm(temperature=0.0)

    # Paso 1: LLM genera la query óptima (respuesta en texto plano)
    query_response = await llm.ainvoke([
        SystemMessage(content=(
            "Eres un experto en búsqueda web. "
            "Genera la mejor query de búsqueda posible (máximo 8 palabras) "
            "para encontrar información relevante y actualizada. "
            "Responde SOLO con la query. Sin comillas, sin explicaciones."
        )),
        HumanMessage(content=f"Necesito buscar información sobre: {state['query']}")
    ])

    search_query = query_response.content.strip().strip('"').strip("'")
    logger.info(f"📝 Query generada por LLM: '{search_query}'")

    # Paso 2: Invocar la tool de búsqueda directamente
    try:
        raw_results = await search_web.ainvoke({"query": search_query})

        # LOG CRÍTICO: ver exactamente qué devuelve la búsqueda
        logger.info(f"📦 Resultados recibidos ({len(raw_results)} chars):")
        logger.info(f"   PREVIEW: {raw_results[:300]}...")

    except Exception as e:
        logger.error(f"❌ Error en search_web: {e}")
        raw_results = f"Error al buscar: {str(e)}. Responde con tu conocimiento base."

    return {
        "search_results": raw_results,
        "steps_taken": state.get("steps_taken", []) + [
            f"Researcher: búsqueda → '{search_query}'"
        ]
    }


async def analyst_node(state: AgentState) -> dict:
    """Procesa los resultados de búsqueda y extrae los puntos clave."""
    logger.info("📊 Analyst: procesando resultados...")

    search_data = state.get("search_results", "")

    # Log para debug en demo
    logger.info(f"📊 Analyst recibe {len(search_data)} chars de search_results")

    if not search_data or "No se encontraron" in search_data or len(search_data) < 50:
        logger.warning("⚠️  Analyst recibió resultados vacíos o insuficientes")
        # Pasar sin transformar para que el responder lo maneje
        return {
            "search_results": search_data,
            "steps_taken": state.get("steps_taken", []) + ["Analyst: sin resultados suficientes"]
        }

    llm = get_llm(temperature=0.3)

    response = await llm.ainvoke([
        SystemMessage(content=(
            "Eres un analista experto. Extrae y resume los puntos más relevantes "
            "de la información encontrada. Sé específico y usa los datos reales. "
            "NO digas 'no hay información disponible' si hay texto en la fuente."
        )),
        HumanMessage(content=(
            f"PREGUNTA ORIGINAL: {state['query']}\n\n"
            f"INFORMACIÓN ENCONTRADA:\n{search_data}\n\n"
            "Extrae los 3-5 puntos más importantes basándote en la información anterior."
        ))
    ])

    logger.info("✅ Analyst completado")

    return {
        "search_results": f"ANÁLISIS BASADO EN BÚSQUEDA:\n{response.content}",
        "steps_taken": state.get("steps_taken", []) + ["Analyst: análisis completado"]
    }


async def responder_node(state: AgentState) -> dict:
    """Genera la respuesta final incluyendo el historial para memoria real."""
    logger.info("✍️  Responder: generando respuesta final...")

    llm = get_llm(temperature=0.7)

    # System prompt
    messages_for_llm: List[BaseMessage] = [
        SystemMessage(content=(
            "Eres AgentFlow Analyst, un asistente de investigación y análisis. "
            "Proporcionas respuestas claras, precisas y bien estructuradas. "
            "Respondes siempre en el mismo idioma que la pregunta. "
            "Usas markdown cuando ayuda a la legibilidad. "
            "IMPORTANTE: Si tienes información de búsqueda, úsala. "
            "Si no tienes información externa, usa tu conocimiento propio pero indícalo."
        ))
    ]

    # Añadir historial previo (MEMORIA)
    history = state.get("messages", [])
    previous = history[:-1] if len(history) > 1 else []
    if previous:
        messages_for_llm.extend(previous)
        logger.info(f"🧠 Memoria: {len(previous)} mensajes previos incluidos")

    # Contexto de búsqueda si existe
    search_data = state.get("search_results", "")
    context_block = ""
    if search_data and len(search_data) > 50 and "No se encontraron" not in search_data:
        context_block = f"\n\n---\nINFORMACIÓN ENCONTRADA EN BÚSQUEDA:\n{search_data}\n---"

    messages_for_llm.append(
        HumanMessage(content=(
            f"Responde a esta consulta de forma clara y útil:\n\n"
            f"{state['query']}"
            f"{context_block}"
        ))
    )

    response = await llm.ainvoke(messages_for_llm)
    final_answer = response.content

    logger.info(f"✅ Respuesta generada ({len(final_answer)} chars)")

    return {
        "final_answer": final_answer,
        "messages": history + [AIMessage(content=final_answer)],
        "steps_taken": state.get("steps_taken", []) + ["Responder: respuesta generada"]
    }


# ================================================
# 4. EDGE CONDICIONAL
# ================================================

def should_search(state: AgentState) -> Literal["researcher", "responder"]:
    return "researcher" if state.get("needs_search", False) else "responder"


# ================================================
# 5. GRAFO
# ================================================

def build_analysis_graph():
    graph = StateGraph(AgentState)

    graph.add_node("router",     router_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyst",    analyst_node)
    graph.add_node("responder",  responder_node)

    graph.set_entry_point("router")

    graph.add_conditional_edges(
        "router", should_search,
        {"researcher": "researcher", "responder": "responder"}
    )

    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst",    "responder")
    graph.add_edge("responder",  END)

    compiled = graph.compile()
    logger.info("✅ Grafo LangGraph v3 compilado")
    return compiled


analysis_graph = build_analysis_graph()
