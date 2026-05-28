from agentflow.tools.search_tool import search_web
from agentflow.tools.calculator_tool import calculate

# Lista de todas las tools disponibles para el agente
ALL_TOOLS = [search_web, calculate]

__all__ = ["search_web", "calculate", "ALL_TOOLS"]
