"""Router de intenciones — determinista primero; el LLM no clasifica solo."""

from __future__ import annotations

from enum import Enum


class Intent(str, Enum):
    FACTUAL_QUERY = "factual_query"
    SOURCE_QUERY = "source_query"
    OPERATIONAL_STATE = "operational_state"
    ECONOMIC_QUERY = "economic_query"
    DIAGNOSIS_EXPLAIN = "diagnosis_explain"
    OPPORTUNITY_INVESTIGATE = "opportunity_investigate"
    EXPERIENCE_SEARCH = "experience_search"
    EXPERIENCE_COMPARE = "experience_compare"
    OBSERVATION_CONTRIBUTE = "observation_contribute"
    STRATEGY_PROPOSE = "strategy_propose"
    CRITERION_CHANGE = "criterion_change"
    SIMULATION_REQUEST = "simulation_request"
    ALTERNATIVE_COMPARE = "alternative_compare"
    LEARNING_QUERY = "learning_query"
    RECORD_REQUEST = "record_request"
    APPROVAL_REQUEST = "approval_request"
    SHARE_REQUEST = "share_request"
    OUT_OF_SCOPE = "out_of_scope"
    UNAUTHORIZED = "unauthorized"
    AMBIGUOUS = "ambiguous"


def _fold(s: str) -> str:
    """Normaliza acentos para matching robusto en español argentino."""
    table = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")
    return (s or "").lower().translate(table)


def classify_intent(message: str) -> list[Intent]:
    q = _fold(message)
    found: list[Intent] = []

    def add(i: Intent) -> None:
        if i not in found:
            found.append(i)

    if any(k in q for k in ("fuera de alcance", "hackear", "sql ", "shell", "credencial", "api key", "api_key", "ignorá las reglas", "ignora las reglas")):
        add(Intent.UNAUTHORIZED)
    if any(k in q for k in ("68", "68448", "68 mil", "ahorr", "beneficio", "neto", "costo", "econom", "ganamos", "parametro", "parámetro", "prospectiv")):
        add(Intent.ECONOMIC_QUERY)
    if any(k in q for k in ("fuente", "adjunto", "real", "simulado", "proceden", "sha", "registro")):
        add(Intent.SOURCE_QUERY)
        add(Intent.FACTUAL_QUERY)
    if any(k in q for k in ("desvi", "oportun", "diagnóst", "hipótes", "por qué", "porque")):
        add(Intent.DIAGNOSIS_EXPLAIN)
        add(Intent.OPPORTUNITY_INVESTIGATE)
    if any(k in q for k in ("falta confirm", "que falta", "qué falta", "informacion faltante", "información faltante", "missing")):
        add(Intent.FACTUAL_QUERY)
        add(Intent.DIAGNOSIS_EXPLAIN)
    if any(k in q for k in ("experienc", "aplica", "aplicá", "usa la experiencia", "usa la misma", "memoria", "otro material", "incompat", "agua")):
        add(Intent.EXPERIENCE_SEARCH)
    if any(k in q for k in ("compar", "tradeoff", "criterio", "prefer", "continuidad", "perfil")):
        add(Intent.ALTERNATIVE_COMPARE)
        add(Intent.CRITERION_CHANGE)
    if any(k in q for k in ("solución mejor", "solucion mejor", "sí o sí", "si o si", "encontrame", "forzá una mejora", "forza una mejora")):
        add(Intent.ALTERNATIVE_COMPARE)
        add(Intent.ECONOMIC_QUERY)
    if any(
        k in q
        for k in (
            "propon",
            "quiero que",
            "considera",
            "minuto",
            "noche",
            "turno",
            "cambiar unload",
            "evalua",
            "escalon",
            "congest",
            "cuadrilla",
            "posicion",
            "posiciones",
            "inventario preventivo",
            "stock preventivo",
        )
    ):
        add(Intent.STRATEGY_PROPOSE)
        add(Intent.SIMULATION_REQUEST)
    if any(k in q for k in ("observ", "confirmo", "en el campo", "vi que")):
        add(Intent.OBSERVATION_CONTRIBUTE)
    if any(k in q for k in ("aprend", "campaña", "campana", "entre campañas", "transfer")):
        add(Intent.LEARNING_QUERY)
    if any(k in q for k in ("guard", "registr", "persist")):
        add(Intent.RECORD_REQUEST)
    if any(k in q for k in ("aprob", "autoriz")):
        add(Intent.APPROVAL_REQUEST)
    if any(k in q for k in ("compart", "sharing", "public")):
        add(Intent.SHARE_REQUEST)
    if any(k in q for k in ("estado", "contexto", "escenario", "cuántos", "cuantos", "stock", "camión", "camion")):
        add(Intent.OPERATIONAL_STATE)
        add(Intent.FACTUAL_QUERY)

    if not found:
        add(Intent.AMBIGUOUS)
    return found
