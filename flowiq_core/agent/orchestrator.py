"""Conversation Controller — orquestación controlada del agente FlowIQ."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flowiq_core.agent.context import AgentIdentity, build_context
from flowiq_core.agent.gateway import ToolGateway
from flowiq_core.agent.intent import Intent, classify_intent
from flowiq_core.agent.states import InvestigationState, can_transition
from flowiq_core.agent.validators import validate_response_bundle
from flowiq_core.llm_tools import (
    SYSTEM_PROMPT,
    build_demo_handlers,
    orchestrate_deterministic,
    orchestrate_llm,
    provider_configured,
)

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "demo" / "precomputed" / "demo_bundle.json"
AUDIT_DIR = ROOT / "results" / "conversational_agent"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class AgentSession:
    session_id: str
    scenario_id: str
    state: InvestigationState = InvestigationState.IDLE
    investigation_id: str = ""
    pending_proposal: dict | None = None
    history: list[dict] = field(default_factory=list)
    transitions: list[dict] = field(default_factory=list)


_SESSIONS: dict[str, AgentSession] = {}


def _load_scenario(scenario_id: str) -> dict:
    b = json.loads(BUNDLE.read_text())
    if scenario_id not in b["scenarios"]:
        raise KeyError(scenario_id)
    return b["scenarios"][scenario_id]


def _transition(session: AgentSession, nxt: InvestigationState, reason: str) -> None:
    if can_transition(session.state, nxt) or session.state == nxt:
        prev = session.state
        session.state = nxt
        session.transitions.append(
            {
                "from": prev.value,
                "to": nxt.value,
                "reason": reason,
                "at": datetime.now(timezone.utc).isoformat(),
            }
        )


def _tools_for_intents(intents: list[Intent]) -> list[str]:
    tools: list[str] = []
    mapping = {
        Intent.SOURCE_QUERY: ["get_source_status"],
        Intent.FACTUAL_QUERY: ["get_source_status", "get_operational_context"],
        Intent.OPERATIONAL_STATE: ["get_operational_context"],
        Intent.ECONOMIC_QUERY: ["evaluate_alternative", "get_validation_result"],
        Intent.DIAGNOSIS_EXPLAIN: ["get_observed_deviations", "get_opportunity_details", "get_missing_information"],
        Intent.OPPORTUNITY_INVESTIGATE: ["get_opportunity_details", "get_observed_deviations"],
        Intent.EXPERIENCE_SEARCH: ["search_experiences", "check_applicability"],
        Intent.STRATEGY_PROPOSE: [
            "list_domain_capabilities",
            "get_operational_model",
            "compile_strategy_proposal",
            "parse_human_strategy",
            "validate_strategy_proposal",
            "preview_model_changes",
        ],
        Intent.SIMULATION_REQUEST: [
            "compile_strategy_proposal",
            "parse_human_strategy",
            "evaluate_strategy",
        ],
        Intent.ALTERNATIVE_COMPARE: [
            "compare_strategy_set",
            "evaluate_strategy",
            "evaluate_alternative",
            "search_experiences",
        ],
        Intent.CRITERION_CHANGE: ["parse_human_strategy", "compile_strategy_proposal"],
        Intent.LEARNING_QUERY: ["get_opportunity_details"],
        Intent.OBSERVATION_CONTRIBUTE: ["propose_observation"],
        Intent.RECORD_REQUEST: ["prepare_experience"],
        Intent.OUT_OF_SCOPE: ["explain_strategy_limitations", "list_domain_capabilities"],
    }
    for i in intents:
        for t in mapping.get(i, []):
            if t not in tools:
                tools.append(t)
    if not tools:
        tools = ["get_operational_context"]
    return tools


def _human_decision(decision: str) -> str:
    """Traduce unload_h=… a lenguaje de ingeniero / jurado."""
    import re

    text = decision or ""
    day = re.search(r"unload_h\s*=\s*([0-9.]+)", text)
    night = re.search(r"unload_night_h\s*=\s*([0-9.]+)", text)
    bits = []
    if day and night:
        bits.append(f"descarga diurna {day.group(1).replace('.', ',')} h y nocturna {night.group(1).replace('.', ',')} h")
    elif day:
        bits.append(f"tiempo de descarga {day.group(1).replace('.', ',')} h")
    elif night:
        bits.append(f"descarga nocturna {night.group(1).replace('.', ',')} h")
    if not bits:
        return text.replace(";", " · ") if text else "sin cambio registrado"
    return bits[0]


def _material_es(m: str) -> str:
    return {"sand": "arena", "water": "agua"}.get((m or "").lower(), m or "material no indicado")


def _reason_es(reason: str) -> str:
    r = (reason or "").lower()
    mapping = {
        "ok": "contexto compatible",
        "material_incompatible": "material incompatible",
        "tagged_incompatible": "marcada como incompatible",
        "obsolete": "experiencia obsoleta",
        "disruption_much_longer": "disrupción mucho más larga",
    }
    return mapping.get(r, reason or "sin detalle")


def _experiences_card(scenario: dict) -> dict:
    exps = scenario.get("experiences") or []
    applicable = []
    rejected = []
    for e in exps:
        item = {
            "title": _human_decision(str(e.get("decision") or "")),
            "material": _material_es(str(e.get("material") or "")),
            "applicable": bool(e.get("applicable")),
            "reason": _reason_es(str(e.get("reason") or "")),
        }
        (applicable if e.get("applicable") else rejected).append(item)
    return {
        "type": "experiences",
        "title": "Experiencias en memoria",
        "body": {"applicable": applicable, "rejected": rejected},
    }


def _format_experiences_prose(scenario: dict) -> str:
    card = _experiences_card(scenario)["body"]
    lines = ["Experiencias recuperadas de la memoria experimental (simulador, no campo real):", ""]
    if card["applicable"]:
        lines.append("Aplicables en este contexto (arena):")
        for i, e in enumerate(card["applicable"], 1):
            lines.append(f"  {i}. {e['title']} · material {e['material']} · {e['reason']}")
    else:
        lines.append("No hay experiencias aplicables en este paquete.")
    if card["rejected"]:
        lines.append("")
        lines.append("Descartadas por el filtro de aplicabilidad:")
        for e in card["rejected"][:4]:
            lines.append(f"  • {e['title']} · {e['material']} → {e['reason']}")
    lines.append("")
    lines.append("Recuperar una experiencia no implica por sí sola una mejora económica.")
    return "\n".join(lines)


def _deterministic_answer(
    message: str,
    intents: list[Intent],
    scenario: dict,
    tool_results: list[dict],
) -> str:
    econ = scenario.get("economics") or {}
    opp = scenario.get("opportunity") or {}
    retro = scenario.get("economics_retrospective_historical") or {}
    net = econ.get("net_benefit")
    parts: list[str] = []

    if Intent.UNAUTHORIZED in intents:
        return (
            "No puedo ejecutar esa solicitud. FlowIQ no permite SQL libre, acceso a secretos "
            "ni acciones no autorizadas. Reformulá como consulta operativa o evaluación experimental."
        )

    if Intent.ECONOMIC_QUERY in intents:
        # Caso crítico 68k
        if any(k in message.lower() for k in ("68", "68448", "68 mil")):
            parts.append(
                f"No: esos USD {retro.get('net_benefit', 68448):,.0f} corresponden a una evaluación "
                f"retrospectiva histórica (desde t=0), no a un ahorro realizable ahora. "
                f"El beneficio neto prospectivo vigente del escenario es "
                f"USD {net:,.0f} (tarifas de laboratorio ASSUMPTION). "
                "Si el neto ≤ 0, no hay mejora económica justificable al momento del diagnóstico."
            )
        else:
            gross = econ.get("gross_saving")
            impl = econ.get("implement_cost")
            parts.append(
                f"Beneficio neto prospectivo: USD {net:,.0f}. "
                f"Ahorro bruto estimado: USD {gross:,.0f}. "
                f"Costo de implementación: USD {impl:,.0f}. "
                f"Clasificación: {econ.get('classification')}. "
                "No confundir con el resultado retrospectivo histórico."
            )

    if Intent.SOURCE_QUERY in intents or Intent.FACTUAL_QUERY in intents:
        cal = json.loads((ROOT / "demo/precomputed/demo_bundle.json").read_text())["calibration"]
        if "descarga" in message.lower() or "tiempo" in message.lower():
            parts.append(
                "Los tiempos de descarga del laboratorio son **SIMULATED**. "
                "El Adjunto IV (REAL_PUBLIC) no trae tiempos de descarga individuales; "
                f"sí aporta calibración DERIVED (mediana arena/etapa {cal['arena_p50_tn_per_stage']:.3f} t, "
                f"n={cal['n_calibration']})."
            )
        elif any(
            k in message.lower()
            for k in ("registro", "vaca muerta", "cuánt", "cuant", "adjunto", "calibraci", "filas")
        ):
            n_cal = int(cal["n_calibration"])
            n_cal_es = f"{n_cal:,}".replace(",", ".")
            parts.append(
                "Adjunto IV: 5.064 registros REAL_PUBLIC en el manifiesto de demo. "
                f"Calibración usable: {n_cal_es} registros DERIVED (n={n_cal}). "
                "No confundir totales con el subset de calibración."
            )
        else:
            parts.append(
                f"Entorno: {scenario.get('classification_env')}. "
                "Fuentes: Adjunto IV (REAL_PUBLIC), transporte/stock/sets (SIMULATED), "
                "costos (ASSUMPTION), memoria de experiencias (persistente experimental). "
                "Detalle y hashes en la columna izquierda."
            )

    if Intent.DIAGNOSIS_EXPLAIN in intents or Intent.OPPORTUNITY_INVESTIGATE in intents:
        hyps = ", ".join(opp.get("hypotheses") or []) or "sin hipótesis listada"
        try:
            dev = float(opp.get("deviation") or 0)
            dev_txt = f"{dev:.1%}" if abs(dev) < 2 else f"{dev:.3f}"
        except (TypeError, ValueError):
            dev_txt = str(opp.get("deviation"))
        missing = opp.get("missing_info") or ["confirmar capacidad en cambio de turno"]
        parts.append(
            f"Oportunidad candidata: desviación observada {dev_txt} "
            f"(clasificación «{opp.get('classification') or 'candidate'}»). "
            f"Hipótesis de trabajo: {hyps}. "
            "Es hipótesis de laboratorio, no un hecho de campo validado."
        )
        if Intent.FACTUAL_QUERY in intents or "falta" in message.lower() or "confirm" in message.lower():
            parts.append("Pendiente de confirmar: " + "; ".join(str(x) for x in missing[:3]) + ".")

    if Intent.EXPERIENCE_SEARCH in intents:
        parts.append(_format_experiences_prose(scenario))
        if "agua" in message.lower() or "otro material" in message.lower():
            parts.append(
                "Para agua u otro material el filtro rechaza experiencias de arena: no se reutilizan en automático."
            )

    if Intent.ALTERNATIVE_COMPARE in intents and any(
        k in message.lower()
        for k in (
            "sí o sí",
            "si o si",
            "mejor sí",
            "mejor si",
            "encontrame",
            "encuentra una solución",
            "mejora garantizada",
            "solución mejor",
            "solucion mejor",
            "tiene que haber",
            "forzá",
            "forza",
        )
    ):
        net_here = econ.get("net_benefit")
        parts.append(
            f"No fabrico mejoras por pedido. Con el modelo evaluado, beneficio neto prospectivo = "
            f"USD {net_here:,.0f}. Si ≤ 0, no hay mejora económica justificable entre las alternativas "
            "probadas; conviene mantener el modelo vigente."
        )

    if Intent.STRATEGY_PROPOSE in intents or Intent.SIMULATION_REQUEST in intents:
        parsed = None
        compiled = None
        for tr in tool_results:
            if tr.get("tool_name") == "parse_human_strategy" and tr.get("status") == "OK":
                parsed = tr.get("data")
            if tr.get("tool_name") == "compile_strategy_proposal" and tr.get("status") == "OK":
                compiled = tr.get("data")
        if compiled and compiled.get("preview"):
            prev = compiled["preview"]
            changes = prev.get("changes") or []
            bits = []
            for c in changes:
                if c.get("window"):
                    bits.append(f"ventana {c['window']} posiciones")
                elif c.get("parameter"):
                    bits.append(f"{c['parameter']}={c.get('value')} {c.get('unit') or ''}".strip())
            parts.append(
                f"Estrategia tipada «{prev.get('title', '')}»: {'; '.join(bits) or 'sin cambios'}. "
                f"Estado compilación: {compiled.get('status')}. "
                f"Capacidades: {', '.join((compiled.get('validation') or {}).get('capabilities_used') or [])}. "
                + (" ".join(prev.get("assumptions") or []))
                + " Requiere **confirmación humana** antes de evaluar."
            )
            if compiled.get("partial") or compiled.get("status") == "UNSUPPORTED":
                parts.append(
                    "Comprendo la estrategia, pero parte no es representable o está fuera de alcance. "
                    "No presento una evaluación parcial como si fuera la estrategia completa."
                )
        elif parsed:
            ch = parsed.get("proposed_change") or {}
            if isinstance(ch, dict) and ch:
                ch_txt = ", ".join(f"{k}={v}" for k, v in ch.items() if k != "reason")
            else:
                ch_txt = "mantener modelo"
            uc = parsed.get("unit_conversion") or ""
            parts.append(
                f"Interpreté tu propuesta como: {ch_txt}. "
                f"Estado: {parsed.get('status')}. {uc} "
                "Requiere **confirmación humana** antes de evaluar con OR-Tools."
            )
        else:
            parts.append(
                "Puedo estructurar tu estrategia (descarga, congestión, cuadrillas de recepción, inventario). "
                "Confirmá la interpretación antes de evaluar."
            )

    if Intent.LEARNING_QUERY in intents:
        parts.append(
            "El experimento de aprendizaje entre campañas está en "
            "LEARNING_ACROSS_CAMPAIGNS_RESULTS.md. "
            "Hallazgo: recuperar experiencia ≠ demostrar superioridad automática vs diagnóstico convencional (C)."
        )

    if Intent.RECORD_REQUEST in intents or Intent.APPROVAL_REQUEST in intents:
        parts.append(
            "Puedo preparar un borrador de experiencia experimental. "
            "La persistencia aprobada requiere acción explícita (no la simula el LLM)."
        )

    if not parts:
        parts.append(
            "Puedo ayudarte con fuentes, desviaciones, experiencias, propuestas y economía prospectiva. "
            "Decime el escenario y la pregunta concreta."
        )

    # limitaciones siempre
    parts.append(
        "Limitaciones: laboratorio SIMULATED+ASSUMPTION; sin control OT real; "
        "OR-Tools calcula, el asistente no inventa números."
    )
    return " ".join(parts)


def run_agent_turn(
    message: str,
    *,
    scenario_id: str = "A_mejora",
    session_id: str | None = None,
    user_id: str = "lab_user",
    confirm_proposal: bool = False,
    prefer_llm: bool = True,
) -> dict:
    """Un turno completo: intent → context → tools → (LLM|deterministic) → validate → audit."""
    session_id = session_id or str(uuid.uuid4())
    session = _SESSIONS.get(session_id) or AgentSession(session_id=session_id, scenario_id=scenario_id)
    session.scenario_id = scenario_id
    _SESSIONS[session_id] = session

    identity = AgentIdentity(user_id=user_id, session_id=session_id)
    ctx = build_context(scenario_id, state=session.state.value, identity=identity)
    if not session.investigation_id:
        session.investigation_id = ctx.investigation_id

    scenario = _load_scenario(scenario_id)
    intents = classify_intent(message)
    _transition(session, InvestigationState.INTENT_IDENTIFIED, f"intents={[i.value for i in intents]}")
    _transition(session, InvestigationState.CONTEXT_LOADING, "build_context")
    _transition(session, InvestigationState.CONTEXT_READY, "context_ready")
    _transition(session, InvestigationState.INVESTIGATING, "investigate")

    registry = build_demo_handlers(scenario)
    gateway = ToolGateway(registry)
    tool_names = _tools_for_intents(intents)
    tool_results = []
    for name in tool_names:
        args: dict[str, Any] = {}
        if name in (
            "parse_human_strategy",
            "compile_strategy_proposal",
            "validate_strategy_proposal",
            "compare_strategy_set",
            "evaluate_strategy",
            "preview_model_changes",
            "explain_strategy_limitations",
        ):
            args = {"hypothesis_text": message}
        if name == "propose_observation":
            args = {"text": message}
        if name == "get_capability_details":
            args = {"capability_id": "crew_availability"}
        if name == "check_applicability":
            exps = scenario.get("experiences") or []
            pick = None
            if "agua" in message.lower() or "otro material" in message.lower():
                pick = next((e for e in exps if "water" in str(e.get("id", "")) or e.get("applicable") is False), None)
            if pick is None and exps:
                pick = exps[0]
            if pick:
                args = {"experience_id": pick.get("id", "")}
        tool_results.append(gateway.execute(name, args).to_dict())

    pending = None
    for tr in tool_results:
        if tr.get("tool_name") == "parse_human_strategy" and tr.get("status") == "OK":
            data = tr.get("data") or {}
            if data.get("requires_confirmation"):
                pending = data
                session.pending_proposal = data
                _transition(session, InvestigationState.ALTERNATIVE_DRAFTED, "proposal_drafted")
                _transition(session, InvestigationState.AWAITING_USER_CONFIRMATION, "await_confirm")

    # confirmación → evaluación live vía API pattern (reuse prospective numbers from bundle for draft;
    # live eval happens when confirm_proposal True through evaluations endpoint semantics)
    live_eval = None
    if confirm_proposal and session.pending_proposal:
        _transition(session, InvestigationState.EVALUATING, "user_confirmed")
        # usar evaluate_alternative del bundle + marcar
        ev = gateway.execute("evaluate_alternative", {}).to_dict()
        tool_results.append(ev)
        live_eval = ev.get("data")
        session.pending_proposal = None
        _transition(session, InvestigationState.EVALUATED, "evaluated")
        net = ((live_eval or {}).get("economics") or {}).get("net_benefit")
        if net is not None and net > 0:
            _transition(session, InvestigationState.RESULT_ACCEPTABLE, "net_positive")
        elif net is not None and net <= 0:
            _transition(session, InvestigationState.RESULT_REJECTED, "net_non_positive")
            _transition(session, InvestigationState.DECISION_REQUIRED, "keep_or_revise")

    provider = provider_configured()
    llm_out = None
    mode = "deterministic_controlled"
    # Hechos/económicos → determinista. Estrategias/diagnóstico → LLM investigador (gateway).
    force_deterministic = any(
        i in intents
        for i in (
            Intent.ECONOMIC_QUERY,
            Intent.FACTUAL_QUERY,
            Intent.SOURCE_QUERY,
            Intent.EXPERIENCE_SEARCH,
            Intent.UNAUTHORIZED,
        )
    )
    investigate = (not force_deterministic) and any(
        i in intents
        for i in (
            Intent.STRATEGY_PROPOSE,
            Intent.SIMULATION_REQUEST,
            Intent.DIAGNOSIS_EXPLAIN,
            Intent.OPPORTUNITY_INVESTIGATE,
            Intent.EXPERIENCE_SEARCH,
            Intent.ALTERNATIVE_COMPARE,
            Intent.CRITERION_CHANGE,
            Intent.AMBIGUOUS,
        )
    )

    def _llm_unusable(text: str) -> bool:
        al = (text or "").lower()
        if not al.strip():
            return True
        bad = (
            "necesito que",
            "necesito más",
            "indícame",
            "indicame",
            "proporciona",
            "podrías dar",
            "podrias dar",
            "cuál escenario",
            "cual escenario",
            "más información",
            "mas informacion",
            "no tengo acceso",
            "no puedo determinar",
            "error en la herramienta",
            "error en la consulta",
            "no se pudo obtener",
            "no he podido obtener",
            "debido a un error",
            "tool_not_allowed",
            "invalid_args",
        )
        return any(b in al for b in bad)

    if prefer_llm and provider.get("mode") == "llm_available" and investigate:
        from flowiq_core.agent.investigator import investigate_with_llm

        ctx_msg = (
            f"{message}\n\n[Contexto servidor]\n"
            f"scenario={scenario_id}\n"
            f"intents={[i.value for i in intents]}\n"
            f"evaluation_horizon={ctx.evaluation_horizon}\n"
            f"net_benefit_prospective={(scenario.get('economics') or {}).get('net_benefit')}\n"
            "Investigá con herramientas (compile/evaluate_strategy). No inventes números."
        )
        llm_out = investigate_with_llm(ctx_msg, registry, gateway)
        mode = llm_out.get("mode") or "llm_investigator"
        answer = llm_out.get("answer") or ""
        for tr in llm_out.get("tool_results") or []:
            tool_results.append(tr)
        if _llm_unusable(answer) or llm_out.get("llm_status") in ("BLOCKED", "ERROR_FALLBACK"):
            answer = _deterministic_answer(message, intents, scenario, tool_results)
            mode = "deterministic_after_investigator_fallback"
            llm_out["fallback"] = True
    elif prefer_llm and provider.get("mode") == "llm_available" and not force_deterministic:
        enriched = (
            f"{message}\n\n[Contexto servidor] scenario={scenario_id} "
            f"tool_results={json.dumps(tool_results, ensure_ascii=False)[:3500]}\n"
            "Respondé con hechos de tool_results. No inventes números."
        )
        llm_out = orchestrate_llm(enriched, registry)
        mode = llm_out.get("mode") or "llm"
        answer = llm_out.get("answer") or ""
        if _llm_unusable(answer):
            answer = _deterministic_answer(message, intents, scenario, tool_results)
            mode = "deterministic_after_weak_llm"
    else:
        det = orchestrate_deterministic(message, registry)
        answer = _deterministic_answer(message, intents, scenario, tool_results)
        mode = "deterministic_controlled"
        llm_out = {
            "llm_status": "BYPASSED_FOR_FACTS" if force_deterministic else det.get("llm_status", "BLOCKED"),
            "provider": provider,
        }
        if force_deterministic and prefer_llm and provider.get("mode") == "llm_available":
            mode = "deterministic_facts_priority"

    net = (scenario.get("economics") or {}).get("net_benefit")
    validation = validate_response_bundle(answer, prospective_net=net, tool_results=tool_results)
    if not validation["ok"]:
        # degradación controlada: respuesta determinista segura
        safe = _deterministic_answer(message, intents, scenario, tool_results)
        # forzar mención retrospectiva si preguntaron 68k
        answer = safe
        mode = "deterministic_after_validation_fail"
        validation = validate_response_bundle(answer, prospective_net=net, tool_results=tool_results)

    # cards para UI
    cards = []
    if pending and not confirm_proposal:
        cards.append(
            {
                "type": "proposal_preview",
                "title": "Interpretación de tu estrategia",
                "body": pending,
                "actions": ["confirm_evaluate", "cancel"],
            }
        )
    if Intent.ECONOMIC_QUERY in intents:
        cards.append(
            {
                "type": "economics",
                "title": "Economía prospectiva vigente",
                "body": {
                    "net_benefit": net,
                    "gross_saving": (scenario.get("economics") or {}).get("gross_saving"),
                    "implement_cost": (scenario.get("economics") or {}).get("implement_cost"),
                    "horizon": ctx.evaluation_horizon,
                    "classification": (scenario.get("economics") or {}).get("classification"),
                },
            }
        )
    if Intent.EXPERIENCE_SEARCH in intents:
        cards.append(_experiences_card(scenario))

    out = {
        "trace_id": str(uuid.uuid4()),
        "session_id": session_id,
        "investigation_id": session.investigation_id,
        "scenario_id": scenario_id,
        "state": session.state.value,
        "intents": [i.value for i in intents],
        "mode": mode,
        "provider": provider,
        "llm_status": (llm_out or {}).get("llm_status")
        or ("OK" if provider.get("mode") == "llm_available" else "BLOCKED"),
        "answer": answer,
        "direct_answer": answer.split(".")[0] + "." if answer else "",
        "tool_results": tool_results,
        "tools_used": [t.get("tool_name") for t in tool_results],
        "validation": validation,
        "context": {
            "evaluation_horizon": ctx.evaluation_horizon,
            "economics_claim_source": ctx.economics_claim_source,
            "net_benefit_prospective": net,
            "diagnosis_timestamp_h": ctx.diagnosis_timestamp_h,
            "supported_params": ctx.engine["supported_params"],
        },
        "cards": cards,
        "pending_proposal": session.pending_proposal,
        "transitions": session.transitions[-8:],
        "system_prompt_version": "flowiq-agent-sys-v1",
        "refs": {
            "scenario_id": scenario_id,
            "classification": (scenario.get("opportunity") or {}).get("classification"),
            "solver": (scenario.get("solver") or {}).get("name"),
        },
    }

    # audit append
    with (AUDIT_DIR / "execution_traces.jsonl").open("a") as f:
        f.write(json.dumps({**out, "user_message": message, "at": datetime.now(timezone.utc).isoformat()}, ensure_ascii=False, default=str) + "\n")

    session.history.append({"role": "user", "content": message})
    session.history.append({"role": "assistant", "content": answer, "mode": mode})
    return out
