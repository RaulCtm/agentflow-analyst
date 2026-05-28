"""
AgentFlow Analyst — Agente Principal
=====================================

Orquesta entre el grafo LangGraph y la chain simple.
Es la capa que decide qué sistema usar y gestiona la memoria.
"""

from langchain_core.messages import HumanMessage
from agentflow.graphs.analysis_graph import analysis_graph
from agentflow.chains.simple_chain import run_simple_chain
from agentflow.memory.store import conversation_store
from agentflow.config import settings
import logging

logger = logging.getLogger(__name__)

# Respuestas pre-grabadas para demo sin API (Plan B)
FALLBACK_RESPONSES = {
    "langchain": (
        "**LangChain** es el framework más usado para construir aplicaciones con LLMs. "
        "Permite encadenar prompts, tools y modelos usando LCEL (LangChain Expression Language). "
        "El operador `|` permite componer chains: `prompt | llm | parser`."
    ),
    "langgraph": (
        "**LangGraph** extiende LangChain con grafos de estado. Permite crear agentes complejos "
        "con flujos no lineales, decisiones condicionales y ciclos. "
        "Ideal para sistemas multi-agente y workflows empresariales."
    ),
    "default": (
        "Soy **AgentFlow Analyst**, un asistente de análisis construido con LangChain y LangGraph. "
        "Puedo buscar información en la web, recordar conversaciones anteriores y analizar datos. "
        "Esta es una demo para el Bootcamp de IA. ¡Prueba a preguntarme algo sobre IA o tecnología!"
    )
}


class AnalystAgent:
    """
    Agente principal que orquesta todo el sistema.

    Responsabilidades:
    - Gestionar la memoria de conversación por sesión
    - Decidir si usar el grafo completo o la chain simple
    - Manejar errores y fallbacks
    """

    async def run(
        self,
        query: str,
        session_id: str = "default"
    ) -> dict:
        """
        Procesa una consulta del usuario.

        Args:
            query: La pregunta o consulta del usuario.
            session_id: Identificador único de la sesión.

        Returns:
            dict con: answer, steps_taken, session_id
        """
        logger.info(f"🤖 Agente procesando: {query[:60]}... [sesión: {session_id}]")

        # Recuperar historial de la sesión
        history = conversation_store.get_history(session_id)

        # Modo demo sin API key
        if settings.DEMO_MODE:
            return self._fallback_response(query, session_id)

        try:
            # Añadir mensaje del usuario al historial
            user_message = HumanMessage(content=query)
            conversation_store.add_message(session_id, user_message)

            # Ejecutar el grafo LangGraph
            initial_state = {
                "messages": history + [user_message],
                "query": query,
                "needs_search": False,
                "search_results": "",
                "steps_taken": [],
                "final_answer": "",
            }

            result = await analysis_graph.ainvoke(initial_state)

            answer = result.get("final_answer", "No pude generar una respuesta.")
            steps = result.get("steps_taken", [])

            # Guardar respuesta en memoria
            from langchain_core.messages import AIMessage
            conversation_store.add_message(session_id, AIMessage(content=answer))

            logger.info(f"✅ Respuesta generada en {len(steps)} pasos")

            return {
                "answer": answer,
                "steps_taken": steps,
                "session_id": session_id,
                "used_search": result.get("needs_search", False),
            }

        except Exception as e:
            logger.error(f"❌ Error en agente: {e}")
            return {
                "answer": f"Error al procesar la consulta: {str(e)}. Verifica tu GROQ_API_KEY en console.groq.com.",
                "steps_taken": ["Error en el procesamiento"],
                "session_id": session_id,
                "used_search": False,
            }

    def _fallback_response(self, query: str, session_id: str) -> dict:
        """Respuesta pre-grabada cuando no hay API key (modo demo)."""
        query_lower = query.lower()

        if "langchain" in query_lower:
            answer = FALLBACK_RESPONSES["langchain"]
        elif "langgraph" in query_lower:
            answer = FALLBACK_RESPONSES["langgraph"]
        else:
            answer = FALLBACK_RESPONSES["default"]

        return {
            "answer": answer + "\n\n*[Modo demo: configura GROQ_API_KEY para respuestas reales]*",
            "steps_taken": ["Router: respuesta directa (modo demo)"],
            "session_id": session_id,
            "used_search": False,
        }


# Instancia global del agente
analyst_agent = AnalystAgent()
