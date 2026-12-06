"""Herramientas estructuradas para LLM — validación server-side; sin código arbitrario.

Sin API key: modo determinista (`/api/chat`, `/api/chat/tools`).
Con OPENAI_API_KEY / ANTHROPIC_API_KEY: orquestación LLM real vía tools.
Los costos NUNCA los calcula el LLM — solo lee resultados del motor.
"""

from __future__ import annotations

import inspect
import json
import os
from typing import Any, Callable

import httpx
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
    "parse_human_strategy",
    "list_domain_capabilities",
    "get_capability_details",
    "compile_strategy_proposal",
    "validate_strategy_proposal",
    "compare_strategy_set",
    "evaluate_strategy",
    "explain_strategy_limitations",
    "get_operational_model",
    "preview_model_changes",
    "anticipate_operational_risks",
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

_TOOL_DESCRIPTIONS = {
    "get_source_status": "Estado y clasificación de fuentes de datos",
    "get_operational_context": "Belief operativo y contexto del escenario",
    "get_observed_deviations": "Desviaciones observadas e hipótesis",
    "get_opportunity_details": "Detalle de la oportunidad candidata (sin argumentos)",
    "search_experiences": "Lista experiencias en memoria del escenario (sin argumentos)",
    "check_applicability": "Verifica aplicabilidad de una experiencia",
    "propose_observation": "Borrador de observación humana (requiere confirmación)",
    "get_missing_information": "Información faltante para decidir (sin argumentos)",
    "propose_model_change": "Cambio de modelo propuesto (requiere confirmación)",
    "evaluate_alternative": "Resultados económicos del motor (NO inventar números)",
    "get_validation_result": "Métricas before/after del motor",
    "explain_score": "Componentes del score operativo",
    "prepare_experience": "Borrador de experiencia para aprobación",
    "parse_human_strategy": "Traduce texto humano a parámetros de estrategia o unsupported",
    "list_domain_capabilities": "Capacidades del Engineering Engine",
    "get_capability_details": "Detalle de una capacidad del motor",
    "compile_strategy_proposal": "Compila texto humano a estrategia tipada",
    "validate_strategy_proposal": "Valida una estrategia tipada",
    "compare_strategy_set": "Compara varias estrategias",
    "evaluate_strategy": "Evalúa estrategia con OR-Tools + SimPy",
    "explain_strategy_limitations": "Limitaciones / no soportado",
    "get_operational_model": "Modelo operativo actual",
    "preview_model_changes": "Vista previa de cambios al modelo",
    "anticipate_operational_risks": "FlowIQ Predict: riesgos anticipados (hipótesis, no hechos)",
}

_TOOL_PARAMS: dict[str, dict] = {
    "check_applicability": {
        "type": "object",
        "properties": {"experience_id": {"type": "string"}},
        "additionalProperties": False,
    },
    "propose_observation": {
        "type": "object",
        "properties": {"text": {"type": "string"}},
        "additionalProperties": False,
    },
    "parse_human_strategy": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "compile_strategy_proposal": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "validate_strategy_proposal": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "compare_strategy_set": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "evaluate_strategy": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "preview_model_changes": {
        "type": "object",
        "properties": {
            "hypothesis_text": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    },
    "get_capability_details": {
        "type": "object",
        "properties": {"capability_id": {"type": "string"}, "name": {"type": "string"}},
        "additionalProperties": False,
    },
}

_EMPTY_PARAMS = {"type": "object", "properties": {}, "additionalProperties": False}

TOOL_SCHEMAS_OPENAI = [
    {
        "type": "function",
        "function": {
            "name": name,
            "description": _TOOL_DESCRIPTIONS.get(name, name),
            "parameters": _TOOL_PARAMS.get(name, _EMPTY_PARAMS),
        },
    }
    for name in sorted(ALLOWED_TOOLS)
]


def _filter_handler_args(fn: Callable[..., Any], arguments: dict[str, Any]) -> dict[str, Any]:
    """Ignora kwargs que el handler no declara (el LLM suele inventar scenario/id/k)."""
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return arguments or {}
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
        return dict(arguments or {})
    allowed = {
        name
        for name, p in sig.parameters.items()
        if p.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
    }
    return {k: v for k, v in (arguments or {}).items() if k in allowed}

SYSTEM_PROMPT = """Sos el asistente de FlowIQ (laboratorio Vaca Muerta L17).
Reglas estrictas:
1) NUNCA inventes costos, etapas, ni métricas. Solo usá herramientas.
2) Los números económicos vienen del motor OR-Tools vía evaluate_alternative / get_validation_result.
3) Distinguí replay prospectivo (vigente) vs retrospectivo histórico (no afirmar como ahorro de demo).
4) Si el usuario propone un cambio, usá parse_human_strategy y pedí confirmación humana antes de evaluar.
5) Preferencias ≠ restricciones duras. No rankees personas.
6) Respondé en español argentino, claro y breve, para ingenieros y jurado.
7) Nunca muestres IDs internos (good_0), nombres de tools, JSON, markdown pesado ni parámetros crudos (unload_h).
   Traducí a lenguaje operativo: «descarga diurna 0,5 h», «arena», «no aplicable por material».
8) Si una herramienta falla, no te disculpes en loop: pedí reintento o usá el contexto del servidor.
"""


class ToolRegistry:
    def __init__(self, handlers: dict[str, Callable[..., Any]]):
        self.handlers = handlers

    def run(self, call: ToolCall) -> dict:
        if call.name in FORBIDDEN or call.name not in ALLOWED_TOOLS:
            return {"ok": False, "error": "tool_not_allowed", "name": call.name}
        if call.name not in self.handlers:
            return {"ok": False, "error": "tool_not_implemented", "name": call.name}
        try:
            fn = self.handlers[call.name]
            args = _filter_handler_args(fn, call.arguments or {})
            result = fn(**args)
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


def _minutes_from_text(t: str) -> float | None:
    import re

    m = re.search(r"(\d+(?:[.,]\d+)?)\s*min", t)
    if m:
        return float(m.group(1).replace(",", "."))
    words = {
        "cuarenta y cinco": 45.0,
        "treinta": 30.0,
        "sesenta": 60.0,
        "quince": 15.0,
        "veinte": 20.0,
    }
    for w, mins in words.items():
        if w in t and "min" in t:
            return mins
    return None


def parse_strategy_text(hypothesis_text: str) -> dict:
    """Compat V3 + engine tipado (congestión / cuadrillas / composición)."""
    from flowiq_core.engine.strategy import parse_natural_strategy, strategy_to_preview

    prop = parse_natural_strategy(hypothesis_text or "")
    preview = strategy_to_preview(prop)
    # proyección legacy para demos unload-only
    change: dict = {}
    for o in prop.ops:
        if o.parameter == "unload_h" and o.value is not None:
            change["unload_h"] = float(o.value)
        if o.parameter == "unload_night_h" and o.value is not None:
            change.setdefault("unload_h", 0.5)
            change["unload_night_h"] = float(o.value)
        if o.parameter == "stagger_min_gap_h" and o.value is not None:
            change["stagger_min_gap_h"] = float(o.value)
        if o.parameter == "inventory_safety_stages" and o.value is not None:
            change["inventory_safety_stages"] = float(o.value)
        if o.parameter == "congestion_per_truck_h" and o.value is not None:
            change["congestion_per_truck_h"] = float(o.value)
        if o.op.value == "SET_AVAILABILITY_WINDOW":
            change["crew_capacity_windows"] = [
                [o.window_start_h, o.window_end_h, o.positions]
            ]
            change["discharge_positions"] = 2
    unit_bits = [o.rationale for o in prop.ops if o.rationale]
    status = prop.validation_status if prop.ops else prop.interpretation_kind or "ambiguous"
    if prop.interpretation_kind == "ambiguous" and not prop.ops:
        status = "ambiguous"
    elif prop.interpretation_kind == "unsupported":
        status = "unsupported"
    elif prop.interpretation_kind == "inadmissible":
        status = "inadmissible"
    return {
        "status": status,
        "proposed_change": change,
        "requires_confirmation": bool(prop.ops) and prop.requires_confirmation,
        "unit_conversion": "; ".join(unit_bits),
        "engine_proposal": prop.model_dump(),
        "preview": preview,
        "clarifying_questions": prop.clarifying_questions,
        "interpretation_kind": prop.interpretation_kind,
        "note": None
        if prop.ops
        else (
            "Propuesta ambigua: aclará antes de evaluar. No se fuerza mantener modelo."
            if status == "ambiguous"
            else "No se pudo mapear a capacidades soportadas. No se inventará un resultado."
        ),
    }


def build_demo_handlers(bundle_scenario: dict) -> ToolRegistry:
    """Handlers de lectura sobre el paquete demo — sin side effects peligrosos."""

    def get_source_status() -> dict:
        return {
            "note": "ver /api/sources",
            "classification_env": bundle_scenario.get("classification_env"),
            "economics_horizon": (bundle_scenario.get("economics") or {}).get("replay_mode"),
        }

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
        o = dict(bundle_scenario.get("opportunity") or {})
        # no filtrar números del motor; sí aclarar horizonte
        o["evaluation_horizon"] = "prospective_at_t_diag"
        return o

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
        econ = bundle_scenario.get("economics") or {}
        return {
            "economics": econ,
            "evaluation_horizon": econ.get("replay_mode", "prospective_belief_change_at"),
            "solver": bundle_scenario.get("solver"),
            "note": "Cálculo determinista del motor; no del LLM. Retrospectivo histórico no se usa como claim.",
            "retrospective_historical_excluded_from_claim": True,
        }

    def get_validation_result() -> dict:
        return {
            "before": bundle_scenario.get("before"),
            "after": bundle_scenario.get("after"),
            "evaluation_horizon": (bundle_scenario.get("before") or {}).get("replay_mode"),
        }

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

    def parse_human_strategy(hypothesis_text: str = "", text: str = "") -> dict:
        return parse_strategy_text(hypothesis_text or text)

    def list_domain_capabilities() -> list:
        from flowiq_core.engine.registry import list_capabilities

        return list_capabilities()

    def get_capability_details(capability_id: str = "", name: str = "") -> dict:
        from flowiq_core.engine.registry import get_capability

        cid = capability_id or name
        return get_capability(cid) or {"error": "not_found", "capability_id": cid}

    def compile_strategy_proposal(hypothesis_text: str = "", text: str = "") -> dict:
        from flowiq_core.engine.compiler import compile_strategy

        return compile_strategy(hypothesis_text or text)

    def validate_strategy_proposal(hypothesis_text: str = "", text: str = "") -> dict:
        from flowiq_core.engine.compiler import validate_strategy
        from flowiq_core.engine.strategy import parse_natural_strategy

        return validate_strategy(parse_natural_strategy(hypothesis_text or text))

    def compare_strategy_set(hypothesis_text: str = "", text: str = "") -> dict:
        """Evalúa estrategia tipada vs baseline con policy_ortools + SimPy."""
        from flowiq_core.engine.evaluate import evaluate_strategy_set

        raw = hypothesis_text or text
        parts = [p.strip() for p in raw.split("||") if p.strip()] or [raw]
        return evaluate_strategy_set(parts, mechanism="crew_change", include_combined=len(parts) >= 2)

    def evaluate_strategy(hypothesis_text: str = "", text: str = "") -> dict:
        """Compila + puente OR-Tools + simulación prospectiva."""
        from flowiq_core.engine.compiler import compile_strategy
        from flowiq_core.engine.evaluate import run_belief_pair
        from flowiq_core.engine.optimizer_bridge import compare_solver_effect
        from simulation.world import OperationalBelief

        c = compile_strategy(hypothesis_text or text)
        if c.get("belief_obj") is None:
            return {"status": c.get("status"), "validation": c.get("validation"), "solver_invoked": False}
        base = OperationalBelief(unload_h=0.5)
        bridge = compare_solver_effect(base, c["belief_obj"], seed=7, mechanism="crew_change")
        ev = run_belief_pair(base, c["belief_obj"], seed=7, mechanism="crew_change")
        return {
            "status": "OK",
            "preview": c.get("preview"),
            "hash": c.get("hash"),
            "optimizer_bridge": {
                "solver_invoked": bridge["solver_invoked"],
                "deficits_changed": bridge["deficits_changed"],
                "assignments_changed": bridge["assignments_changed"],
                "full_sim_after": bridge["full_sim_after"],
                "path": bridge["instant_after"]["path"],
            },
            "economics": ev["economics"],
            "evaluation_horizon": "prospective_belief_change_at",
            "requires_confirmation_note": "Resultado experimental; confirmación humana para persistir.",
        }

    def get_operational_model() -> dict:
        b = bundle_scenario.get("belief_before") or {}
        return {
            "belief_before": b,
            "belief_after": bundle_scenario.get("belief_after"),
            "supported_extensions": [
                "unload_h",
                "unload_night_h",
                "discharge_positions",
                "crew_capacity_windows",
                "stagger_min_gap_h",
                "inventory_safety_stages",
                "congestion_per_truck_h",
            ],
            "optimizer": "OR-Tools CP-SAT vía policy_ortools",
            "simulator": "SimPy SandLogisticsSimV2",
        }

    def preview_model_changes(hypothesis_text: str = "", text: str = "") -> dict:
        from flowiq_core.engine.compiler import compile_strategy

        c = compile_strategy(hypothesis_text or text)
        c.pop("belief_obj", None)
        return c

    def anticipate_operational_risks() -> dict:
        from flowiq_core.predict import predict_snapshot

        return predict_snapshot(bundle_scenario)

    def explain_strategy_limitations(hypothesis_text: str = "", text: str = "") -> dict:
        from flowiq_core.engine.compiler import compile_strategy

        c = compile_strategy(hypothesis_text or text)
        return {
            "status": c["status"],
            "unsupported": c["validation"].get("unsupported"),
            "issues": c["validation"].get("issues"),
            "capabilities_used": c["validation"].get("capabilities_used"),
            "note": c.get("note"),
            "preview": c.get("preview"),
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
            "parse_human_strategy": parse_human_strategy,
            "list_domain_capabilities": list_domain_capabilities,
            "get_capability_details": get_capability_details,
            "compile_strategy_proposal": compile_strategy_proposal,
            "validate_strategy_proposal": validate_strategy_proposal,
            "compare_strategy_set": compare_strategy_set,
            "evaluate_strategy": evaluate_strategy,
            "get_operational_model": get_operational_model,
            "preview_model_changes": preview_model_changes,
            "anticipate_operational_risks": anticipate_operational_risks,
            "explain_strategy_limitations": explain_strategy_limitations,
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
    if any(k in q for k in ("costo", "evalu", "mejor", "beneficio", "neto")):
        calls.append(ToolCall(name="evaluate_alternative"))
    if any(k in q for k in ("propon", "cambiar", "noche", "mantener", "estrateg")):
        calls.append(ToolCall(name="parse_human_strategy", arguments={"hypothesis_text": question}))
    if not calls:
        calls.append(ToolCall(name="get_operational_context"))
    results = [registry.run(c) for c in calls]
    # respuesta legible, no JSON crudo
    bits = []
    for r in results:
        if not r.get("ok"):
            bits.append(f"{r.get('name')}: error {r.get('error')}")
            continue
        name = r["name"]
        res = r["result"]
        if name == "evaluate_alternative":
            e = (res or {}).get("economics") or {}
            bits.append(
                f"Economía {e.get('replay_mode', 'prospectivo')}: neto {e.get('net_benefit')} USD "
                f"(bruto {e.get('gross_saving')}, implementar {e.get('implement_cost')}). "
                "Cifras del motor; ASSUMPTION de tarifas."
            )
        elif name == "parse_human_strategy":
            bits.append(
                f"Interpretación: {res.get('status')}. Cambio: {res.get('proposed_change')}. "
                f"{'Requiere confirmación humana.' if res.get('requires_confirmation') else res.get('note', '')}"
            )
        else:
            bits.append(f"{name}: {json.dumps(res, ensure_ascii=False)[:400]}")
    return {
        "mode": "deterministic_tools",
        "provider": provider_configured(),
        "tool_results": results,
        "tools_used": [c.name for c in calls],
        "answer": " ".join(bits)[:2500],
    }


def _openai_chat(message: str, registry: ToolRegistry) -> dict:
    key = os.environ["OPENAI_API_KEY"]
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": message},
    ]
    tools_used: list[str] = []
    tool_results: list[dict] = []
    with httpx.Client(timeout=60.0) as client:
        for _ in range(4):
            resp = client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={
                    "model": model,
                    "messages": messages,
                    "tools": TOOL_SCHEMAS_OPENAI,
                    "tool_choice": "auto",
                    "temperature": 0.2,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            choice = data["choices"][0]["message"]
            tool_calls = choice.get("tool_calls") or []
            if not tool_calls:
                return {
                    "mode": "llm_openai",
                    "provider": provider_configured(),
                    "model": model,
                    "tools_used": tools_used,
                    "tool_results": tool_results,
                    "answer": choice.get("content") or "",
                }
            messages.append(choice)
            for tc in tool_calls:
                fn = tc["function"]["name"]
                raw_args = tc["function"].get("arguments") or "{}"
                try:
                    args = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
                except json.JSONDecodeError:
                    args = {}
                result = registry.run(ToolCall(name=fn, arguments=args))
                tools_used.append(fn)
                tool_results.append(result)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": json.dumps(result, ensure_ascii=False)[:4000],
                    }
                )
    return {
        "mode": "llm_openai",
        "provider": provider_configured(),
        "model": model,
        "tools_used": tools_used,
        "tool_results": tool_results,
        "answer": "Se alcanzó el límite de pasos de herramientas. Revisá tool_results.",
    }


def _anthropic_chat(message: str, registry: ToolRegistry) -> dict:
    key = os.environ["ANTHROPIC_API_KEY"]
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    tools = [
        {
            "name": s["function"]["name"],
            "description": s["function"]["description"],
            "input_schema": s["function"]["parameters"],
        }
        for s in TOOL_SCHEMAS_OPENAI
    ]
    messages: list[dict] = [{"role": "user", "content": message}]
    tools_used: list[str] = []
    tool_results: list[dict] = []
    with httpx.Client(timeout=60.0) as client:
        for _ in range(4):
            resp = client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": 1024,
                    "system": SYSTEM_PROMPT,
                    "tools": tools,
                    "messages": messages,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data.get("content") or []
            tool_uses = [c for c in content if c.get("type") == "tool_use"]
            texts = [c.get("text", "") for c in content if c.get("type") == "text"]
            if not tool_uses:
                return {
                    "mode": "llm_anthropic",
                    "provider": provider_configured(),
                    "model": model,
                    "tools_used": tools_used,
                    "tool_results": tool_results,
                    "answer": "\n".join(texts).strip(),
                }
            messages.append({"role": "assistant", "content": content})
            result_blocks = []
            for tu in tool_uses:
                result = registry.run(ToolCall(name=tu["name"], arguments=tu.get("input") or {}))
                tools_used.append(tu["name"])
                tool_results.append(result)
                result_blocks.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tu["id"],
                        "content": json.dumps(result, ensure_ascii=False)[:4000],
                    }
                )
            messages.append({"role": "user", "content": result_blocks})
    return {
        "mode": "llm_anthropic",
        "provider": provider_configured(),
        "model": model,
        "tools_used": tools_used,
        "tool_results": tool_results,
        "answer": "Se alcanzó el límite de pasos de herramientas.",
    }


def orchestrate_llm(message: str, registry: ToolRegistry) -> dict:
    """LLM real si hay key; si falla la red, error explícito (no fingir éxito)."""
    cfg = provider_configured()
    if cfg["mode"] != "llm_available":
        out = orchestrate_deterministic(message, registry)
        out["llm_status"] = "BLOCKED"
        out["llm_block_reason"] = (
            "Falta OPENAI_API_KEY o ANTHROPIC_API_KEY en el entorno del servidor. "
            "Exportá la key y reiniciá uvicorn. El fallback determinista sigue activo."
        )
        return out
    try:
        if os.environ.get("OPENAI_API_KEY"):
            out = _openai_chat(message, registry)
        else:
            out = _anthropic_chat(message, registry)
        out["llm_status"] = "OK"
        return out
    except Exception as e:  # noqa: BLE001
        out = orchestrate_deterministic(message, registry)
        out["llm_status"] = "ERROR_FALLBACK"
        out["llm_error"] = str(e)
        out["mode"] = "deterministic_tools_after_llm_error"
        return out
