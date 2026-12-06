"""Herramientas estructuradas para LLM — validación server-side; sin código arbitrario.

Sin API key: modo determinista (misma API de chat existente).
Con OPENAI_API_KEY / ANTHROPIC_API_KEY: el orquestador puede usarse desde /api/chat/llm.
Los costos NUNCA los calcula el LLM.
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable

from pydantic import BaseModel, Field


class ToolCall(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


ALLOWED_TOOLS = {
    "get_source_status",
    "get_operational_context",
    "get_observed_deviations",
    "get_opportunity_details",
    "search_experiences",
    "check_applicability",
    "propose_observation",
    "get_missing_information",
    "propose_model_change",
    "evaluate_alternative",
    "get_validation_result",
    "explain_score",
    "prepare_experience",
}

FORBIDDEN = {
    "sql",
    "exec",
    "shell",
    "read_file",
    "write_file",
    "change_permissions",
    "access_true_world",
}


class ToolRegistry:
    def __init__(self, handlers: dict[str, Callable[..., Any]]):
        self.handlers = handlers

    def run(self, call: ToolCall) -> dict:
        if call.name in FORBIDDEN or call.name not in ALLOWED_TOOLS:
            return {"ok": False, "error": "tool_not_allowed", "name": call.name}
        if call.name not in self.handlers:
            return {"ok": False, "error": "tool_not_implemented", "name": call.name}
        try:
            result = self.handlers[call.name](**call.arguments)
            return {"ok": True, "name": call.name, "result": result}
        except TypeError as e:
            return {"ok": False, "error": f"invalid_args: {e}", "name": call.name}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e), "name": call.name}


def provider_configured() -> dict:
    return {
        "openai": bool(os.environ.get("OPENAI_API_KEY")),
        "anthropic": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "mode": (
            "llm_available"
            if (os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY"))
            else "deterministic_fallback"
        ),
        "note": "Las keys solo viven en el servidor. El navegador nunca las recibe.",
    }


def build_demo_handlers(bundle_scenario: dict) -> ToolRegistry:
    """Handlers de lectura sobre el paquete demo — sin side effects peligrosos."""

    def get_source_status() -> dict:
        return {"note": "ver /api/sources", "classification_env": bundle_scenario.get("classification_env")}

    def get_operational_context() -> dict:
        return {
            "belief": bundle_scenario.get("belief_before"),
            "family": bundle_scenario.get("family"),
            "n_events": bundle_scenario.get("n_unload_events_as_of_tdiag"),
        }

    def get_observed_deviations() -> dict:
        o = bundle_scenario.get("opportunity") or {}
        return {"deviation": o.get("deviation"), "hypotheses": o.get("hypotheses"), "reasons": o.get("reasons")}

    def get_opportunity_details() -> dict:
        return bundle_scenario.get("opportunity") or {}

    def search_experiences() -> list:
        return bundle_scenario.get("experiences") or []

    def check_applicability(experience_id: str = "") -> dict:
        for e in bundle_scenario.get("experiences") or []:
            if e.get("id") == experience_id:
                return {"id": experience_id, "applicable": e.get("applicable"), "reason": e.get("reason")}
        return {"error": "not_found"}

    def propose_observation(text: str = "") -> dict:
        return {"draft": text, "status": "pending_confirmation", "note": "Requiere confirmación humana"}

    def get_missing_information() -> dict:
        o = bundle_scenario.get("opportunity") or {}
        return {"missing": o.get("missing_info") or ["confirmar capacidad en cambio de turno"]}

    def propose_model_change() -> dict:
        o = bundle_scenario.get("opportunity") or {}
        return {"proposed_change": o.get("proposed_change"), "requires_confirmation": True}

    def evaluate_alternative() -> dict:
        return {
            "economics": bundle_scenario.get("economics"),
            "solver": bundle_scenario.get("solver"),
            "note": "Cálculo determinista del motor; no del LLM",
        }

    def get_validation_result() -> dict:
        return {"before": bundle_scenario.get("before"), "after": bundle_scenario.get("after")}

    def explain_score() -> dict:
        return bundle_scenario.get("score_after") or {}

    def prepare_experience() -> dict:
        return {
            "draft": {
                "decision": (bundle_scenario.get("opportunity") or {}).get("proposed_change"),
                "evidence_level": "simulated",
            },
            "status": "pending_approval",
        }

    return ToolRegistry(
        {
            "get_source_status": get_source_status,
            "get_operational_context": get_operational_context,
            "get_observed_deviations": get_observed_deviations,
            "get_opportunity_details": get_opportunity_details,
            "search_experiences": search_experiences,
            "check_applicability": check_applicability,
            "propose_observation": propose_observation,
            "get_missing_information": get_missing_information,
            "propose_model_change": propose_model_change,
            "evaluate_alternative": evaluate_alternative,
            "get_validation_result": get_validation_result,
            "explain_score": explain_score,
            "prepare_experience": prepare_experience,
        }
    )


def orchestrate_deterministic(question: str, registry: ToolRegistry) -> dict:
    """Sin proveedor: elige herramientas por palabras clave y responde con evidencia."""
    q = question.lower()
    calls: list[ToolCall] = []
    if any(k in q for k in ("fuente", "dato", "adjunto")):
        calls.append(ToolCall(name="get_source_status"))
    if any(k in q for k in ("desvi", "oportun", "detect")):
        calls.append(ToolCall(name="get_observed_deviations"))
    if any(k in q for k in ("experi", "aplica")):
        calls.append(ToolCall(name="search_experiences"))
    if any(k in q for k in ("costo", "evalu", "mejor")):
        calls.append(ToolCall(name="evaluate_alternative"))
    if not calls:
        calls.append(ToolCall(name="get_operational_context"))
    results = [registry.run(c) for c in calls]
    return {
        "mode": "deterministic_tools",
        "provider": provider_configured(),
        "tool_results": results,
        "answer": json.dumps(results, ensure_ascii=False)[:2000],
    }
