"""
AgentFlow Analyst — Chain Simple con LCEL
Demuestra LangChain Expression Language (LCEL).
"""

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import BaseMessage
from agentflow.config import settings
from typing import List
import logging

logger = logging.getLogger(__name__)

SIMPLE_SYSTEM_PROMPT = """Eres AgentFlow, un asistente de análisis inteligente.
Eres conciso, preciso y útil. Respondes en el mismo idioma que la pregunta.
Si no sabes algo con certeza, lo dices claramente.
"""

def build_simple_chain():
    """
    Construye una chain LCEL simple.

    Flujo: Prompt → LLM → OutputParser

    chain = prompt | llm | parser   ← magia del pipe operator
    """
    llm = ChatGroq(
        model=settings.GROQ_MODEL,
        temperature=0.7,
        api_key=settings.GROQ_API_KEY,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SIMPLE_SYSTEM_PROMPT),
        ("placeholder", "{history}"),
        ("human", "{question}"),
    ])

    parser = StrOutputParser()

    # 🔑 LCEL: el pipe operator conecta cada pieza
    chain = prompt | llm | parser

    logger.info("✅ Simple chain construida con Groq (llama-3.3-70b-versatile)")
    return chain


simple_chain = build_simple_chain()


async def run_simple_chain(
    question: str,
    history: List[BaseMessage] = None
) -> str:
    history = history or []
    try:
        logger.info(f"⚡ Chain simple ejecutando: {question[:50]}...")
        result = await simple_chain.ainvoke({
            "question": question,
            "history": history,
        })
        return result
    except Exception as e:
        logger.error(f"❌ Error en simple chain: {e}")
        raise
