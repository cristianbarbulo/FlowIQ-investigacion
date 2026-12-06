"""Interpretación de criterio humano: LLM investigador + compilador tipado + fallback.

El LLM no ejecuta ops libres: propone tools; el gateway/compiler validan.
"""

from __future__ import annotations

import json
from typing import Any

from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.registry import list_capabilities
from flowiq_core.llm_tools import build_demo_handlers, provider_configured
from flowiq_core.agent.gateway import ToolGateway


def _extract_compile_from_tools(tool_results: list[dict]) -> dict | None:
    for tr in tool_results or []:
        name = tr.get("tool_name") or tr.get("name")
        if name not in ("compile_strategy_proposal", "validate_strategy_proposal", "preview_model_changes"):
            continue
        data = tr.get("data")
        if data is None and isinstance(tr.get("result"), dict):
            data = tr["result"]
        if not isinstance(data, dict):
            continue
        # gateway wraps as ToolResult.data; registry.run as {ok,result}
        if "compiled_belief" in data or "proposal" in data or "preview" in data:
            return data
        if data.get("ok") and isinstance(data.get("result"), dict):
            inner = data["result"]
            if "compiled_belief" in inner or "proposal" in inner:
                return inner
    return None


def interpret_human_strategy(
    text: str,
    *,
    scenario: dict[str, Any],
    prefer_llm: bool = True,
) -> dict[str, Any]:
    """Devuelve pacquete listo para /api/criteria/custom."""
    text = (text or "").strip()
    caps = list_capabilities()
    caps_brief = [
        {"id": c.get("capability_id"), "status": c.get("status"), "title": c.get("title") or c.get("name")}
        for c in caps
    ]

    # 1) Compilación tipada (siempre, como ancla segura)
    heuristic = compile_strategy(text)
    heuristic.pop("belief_obj", None)

    llm_meta: dict[str, Any] = {
        "used": False,
        "status": "SKIPPED",
        "mode": None,
        "tools_used": [],
    }
    compiled = heuristic
    interpreter = "heuristic_typed"

    provider = provider_configured()
    use_llm = prefer_llm and provider.get("mode") == "llm_available"
    # Si heurística ambigua/unsupported vacía → priorizar LLM; si OK, LLM puede refinar pero no es obligatorio
    needs_llm = use_llm and (
        heuristic.get("status") in ("AMBIGUOUS", "UNSUPPORTED", "INVALID")
        or (heuristic.get("validation") or {}).get("interpretation_kind") == "ambiguous"
        or prefer_llm
    )

    if needs_llm:
        registry = build_demo_handlers(scenario)
        gateway = ToolGateway(registry, max_calls=8)
        # Forzar al menos list + compile vía gateway antes del LLM (contexto)
        gateway.execute("list_domain_capabilities", {})
        pre = gateway.execute("compile_strategy_proposal", {"hypothesis_text": text})
        from flowiq_core.agent.investigator import investigate_with_llm

        prompt = (
            "Sos el investigador de FlowIQ. El ingeniero propuso esta estrategia:\n"
            f"«{text}»\n\n"
            "1) Consultá list_domain_capabilities si hace falta.\n"
            "2) Llamá compile_strategy_proposal con el texto (o una reformulación tipada equivalente).\n"
            "3) Si es ambigua, NO inventes números: explicá qué falta aclarar.\n"
            "4) Si es nueva pero representable (posiciones, escalonamiento, inventario, congestión, cuadrilla), "
            "reformulá en lenguaje operativo claro y compilá.\n"
            "5) No ejecutes evaluate todavía.\n"
            f"Resultado previo del compilador: {json.dumps({k: heuristic.get(k) for k in ('status','validation','preview')}, ensure_ascii=False)[:1800]}"
        )
        llm_out = investigate_with_llm(prompt, registry, gateway)
        llm_meta = {
            "used": True,
            "status": llm_out.get("llm_status"),
            "mode": llm_out.get("mode"),
            "tools_used": llm_out.get("tools_used") or [],
            "answer": (llm_out.get("answer") or "")[:800],
            "fallback": bool(llm_out.get("fallback")),
        }
        extracted = _extract_compile_from_tools(llm_out.get("tool_results") or [])
        # También considerar el pre-compile del gateway si el LLM no devolvió otro
        if extracted is None and pre.status == "OK" and isinstance(pre.data, dict):
            extracted = pre.data
        if extracted and extracted.get("status") in ("OK", "PARTIAL") and extracted.get("proposal"):
            compiled = extracted
            compiled.pop("belief_obj", None)
            interpreter = "llm_investigator+compiler"
        elif extracted and extracted.get("status") == "AMBIGUOUS":
            compiled = extracted
            compiled.pop("belief_obj", None)
            interpreter = "llm_investigator+compiler"
        elif llm_out.get("llm_status") in ("OK",) and heuristic.get("status") == "AMBIGUOUS":
            # LLM respondió en prosa: intentar recompilar si sugiere una reformulación clara
            ans = (llm_out.get("answer") or "").strip()
            if ans and len(ans) < 500:
                retry = compile_strategy(ans)
                retry.pop("belief_obj", None)
                if retry.get("status") in ("OK", "PARTIAL"):
                    compiled = retry
                    interpreter = "llm_prose_reformulation+compiler"

    validation = compiled.get("validation") or {}
    kind = validation.get("interpretation_kind") or compiled.get("status")
    preview = compiled.get("preview") or {}

    return {
        "interpreter": interpreter,
        "llm": llm_meta,
        "engine": "engineering_engine_v1",
        "compile_status": compiled.get("status"),
        "interpretation_kind": kind,
        "proposal": compiled.get("proposal"),
        "preview": preview,
        "validation": validation,
        "hash": compiled.get("hash"),
        "capabilities_available": caps_brief,
        "capabilities_used": validation.get("capabilities_used") or [],
        "clarifying_questions": validation.get("clarifying_questions")
        or preview.get("clarifying_questions")
        or [],
        "note": compiled.get("note"),
        "compiled": compiled,
    }
