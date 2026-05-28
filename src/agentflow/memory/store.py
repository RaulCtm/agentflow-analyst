"""
AgentFlow Analyst — Gestión de Memoria
Memoria conversacional in-memory.
En producción: migrar a Redis o PostgreSQL.
"""

from collections import defaultdict
from typing import List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from agentflow.config import settings
import logging

logger = logging.getLogger(__name__)


class ConversationStore:
    """
    Almacén de conversaciones en memoria.
    Soporta múltiples sesiones simultáneas.
    """

    def __init__(self, max_messages: int = 10):
        self.max_messages = max_messages
        # dict[session_id, List[BaseMessage]]
        self._store: dict[str, List[BaseMessage]] = defaultdict(list)

    def add_message(self, session_id: str, message: BaseMessage) -> None:
        """Añade un mensaje a la sesión."""
        self._store[session_id].append(message)

        # Mantener solo los últimos N mensajes (ventana deslizante)
        if len(self._store[session_id]) > self.max_messages:
            # Siempre eliminar en pares (human + ai) para mantener coherencia
            self._store[session_id] = self._store[session_id][-self.max_messages:]

        logger.debug(f"💬 Sesión {session_id}: {len(self._store[session_id])} mensajes")

    def get_history(self, session_id: str) -> List[BaseMessage]:
        """Recupera el historial de una sesión."""
        return self._store.get(session_id, [])

    def clear_session(self, session_id: str) -> None:
        """Limpia el historial de una sesión."""
        if session_id in self._store:
            del self._store[session_id]
            logger.info(f"🗑️ Sesión {session_id} limpiada")

    def get_all_sessions(self) -> List[str]:
        """Lista todas las sesiones activas."""
        return list(self._store.keys())

    def session_count(self) -> int:
        return len(self._store)


# Instancia global del store (compartida por toda la app)
conversation_store = ConversationStore(
    max_messages=settings.MAX_MEMORY_MESSAGES
)
