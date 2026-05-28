"""
AgentFlow Analyst — Configuración centralizada
Todas las variables de entorno pasan por aquí.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Groq (gratis — console.groq.com)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    # App
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

    # Agente
    MAX_SEARCH_RESULTS: int = int(os.getenv("MAX_SEARCH_RESULTS", "3"))
    MAX_MEMORY_MESSAGES: int = int(os.getenv("MAX_MEMORY_MESSAGES", "10"))
    AGENT_VERBOSE: bool = os.getenv("AGENT_VERBOSE", "true").lower() == "true"

    # Demo mode: respuestas pre-grabadas si no hay API key
    DEMO_MODE: bool = not bool(os.getenv("GROQ_API_KEY", ""))

    def validate(self) -> None:
        if not self.DEMO_MODE and not self.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY no configurada. "
                "Regístrate gratis en console.groq.com, "
                "copia .env.example a .env y añade tu key."
            )


settings = Settings()
