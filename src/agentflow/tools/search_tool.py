"""
AgentFlow Analyst — Tool de Búsqueda v2
========================================

Estrategia de búsqueda con fallback:
  1. DuckDuckGo (intento principal, 3 reintentos)
  2. Wikipedia (fallback si DuckDuckGo falla o devuelve vacío)
"""

from langchain_core.tools import tool
from duckduckgo_search import DDGS
import httpx
import time
import json
import logging

logger = logging.getLogger(__name__)


def _search_duckduckgo(query: str, max_results: int = 4) -> list[dict]:
    """
    Intenta buscar en DuckDuckGo con hasta 3 reintentos.
    Devuelve lista de resultados o lista vacía si falla.
    """
    for attempt in range(3):
        try:
            logger.info(f"🦆 DuckDuckGo intento {attempt + 1}/3: '{query}'")
            with DDGS() as ddgs:
                results = list(ddgs.text(
                    query,
                    max_results=max_results,
                    region="wt-wt",      # Sin restricción de región
                    safesearch="off",
                    timelimit=None,
                ))
            if results:
                logger.info(f"✅ DuckDuckGo devolvió {len(results)} resultados")
                return results
            else:
                logger.warning(f"⚠️  DuckDuckGo devolvió 0 resultados (intento {attempt + 1})")
        except Exception as e:
            logger.warning(f"⚠️  DuckDuckGo error intento {attempt + 1}: {e}")

        if attempt < 2:
            time.sleep(1.5)  # Esperar entre reintentos

    logger.error("❌ DuckDuckGo falló en todos los intentos")
    return []


def _search_wikipedia(query: str) -> str:
    """
    Fallback: busca en la API pública de Wikipedia (siempre disponible).
    Sin API key, sin límites estrictos, muy fiable.
    """
    try:
        logger.info(f"📖 Wikipedia fallback: '{query}'")

        # 1. Buscar títulos relacionados
        search_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 3,
            "format": "json",
            "utf8": 1,
        }
        resp = httpx.get(search_url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            # Intentar en español si no hay resultados en inglés
            params["srsearch"] = query
            search_url = "https://es.wikipedia.org/w/api.php"
            resp = httpx.get(search_url, params=params, timeout=10)
            data = resp.json()
            search_results = data.get("query", {}).get("search", [])

        if not search_results:
            return ""

        # 2. Obtener el extracto del primer resultado
        page_title = search_results[0]["title"]
        extract_params = {
            "action": "query",
            "titles": page_title,
            "prop": "extracts",
            "exintro": True,
            "explaintext": True,
            "exsectionformat": "plain",
            "exchars": 1500,
            "format": "json",
        }
        resp2 = httpx.get(search_url, params=extract_params, timeout=10)
        resp2.raise_for_status()
        pages = resp2.json().get("query", {}).get("pages", {})
        page = next(iter(pages.values()))
        extract = page.get("extract", "")

        if not extract:
            return ""

        logger.info(f"✅ Wikipedia devolvió extracto de '{page_title}'")
        return (
            f"[Wikipedia — {page_title}]\n{extract}\n"
            f"Fuente: https://en.wikipedia.org/wiki/{page_title.replace(' ', '_')}"
        )

    except Exception as e:
        logger.error(f"❌ Wikipedia fallback falló: {e}")
        return ""


@tool
def search_web(query: str) -> str:
    """
    Busca información actualizada en internet.
    Úsala cuando necesites datos recientes, noticias o información
    que no esté en tu conocimiento base.

    Args:
        query: La consulta de búsqueda en lenguaje natural.

    Returns:
        Resultados de búsqueda formateados como texto.
    """
    logger.info(f"🔍 search_web llamada con query: '{query}'")

    # — Intento 1: DuckDuckGo —
    ddg_results = _search_duckduckgo(query)

    if ddg_results:
        formatted = []
        for i, r in enumerate(ddg_results, 1):
            title = r.get("title", "Sin título")
            body  = r.get("body",  "Sin descripción")
            href  = r.get("href",  "")
            formatted.append(f"[{i}] **{title}**\n{body}\nFuente: {href}")
        return "\n\n".join(formatted)

    # — Intento 2: Wikipedia fallback —
    logger.warning("⚠️  DuckDuckGo vacío — usando Wikipedia como fallback")
    wiki_result = _search_wikipedia(query)

    if wiki_result:
        return wiki_result

    # — Sin resultados —
    logger.error("❌ Tanto DuckDuckGo como Wikipedia fallaron")
    return (
        f"No se encontraron resultados de búsqueda para: '{query}'. "
        "Responde con tu conocimiento base si lo tienes."
    )
