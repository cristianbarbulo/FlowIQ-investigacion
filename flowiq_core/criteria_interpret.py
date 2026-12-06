"""Interpretación de criterio humano vía LLM investigador + compilador tipado.

Sin fallback: si se pide LLM y falla / no hay key → ERROR explícito.
prefer_llm=False: solo compilador tipado (modo engine explícito, no es fallback post-error).
"""

from __future__ import annotations

import json
from typing import Any

from flowiq_core.agent.gateway import ToolGateway
from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.registry import list_capabilities
from flowiq_core.llm_tools import build_demo_handlers, provider_configured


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
        if "compiled_belief" in data or "proposal" in data or "preview" in data:
            return data
        if data.get("ok") and isinstance(data.get("result"), dict):
            inner = data["result"]
            if "compiled_belief" in inner or "proposal" in inner:
                return inner
    return None


def _error_pack(text: str, caps_brief: list, err: str, llm_meta: dict | None = None) -> dict[str, Any]:
    return {
        "interpreter": "ERROR",
        "status": "ERROR",
        "llm": llm_meta or {"used": True, "status": "ERROR"},
        "engine": "engineering_engine_v1",
        "compile_status": "ERROR",
        "interpretation_kind": "error",
        "proposal": None,
        "preview": {"title": "ERROR", "changes": [], "clarifying_questions": []},
        "validation": {"ok": False, "status": "ERROR", "issues": [err], "unsupported": [], "capabilities_used": []},
        "hash": None,
        "capabilities_available": caps_brief,
        "capabilities_used": [],
        "clarifying_questions": [],
        "note": f"ERROR: {err}. Sin fallback.",
        "compiled": {"status": "ERROR", "validation": {"interpretation_kind": "error", "issues": [err]}},
        "hypothesis_text": text,
        "error": err,
    }


def interpret_human_strategy(
    text: str,
    *,
    scenario: dict[str, Any],
    prefer_llm: bool = True,
) -> dict[str, Any]:
    text = (text or "").strip()
    caps = list_capabilities()
    caps_brief = [
        {"id": c.get("capability_id"), "status": c.get("status"), "title": c.get("title") or c.get("name")}
        for c in caps
    ]

    # Modo engine explícito (tests de compilador): no es fallback tras fallo de LLM.
    if not prefer_llm:
        compiled = compile_strategy(text)
        compiled.pop("belief_obj", None)
        validation = compiled.get("validation") or {}
        return {
            "interpreter": "compiler_only",
            "llm": {"used": False, "status": "SKIPPED_COMPILER_ONLY"},
            "engine": "engineering_engine_v1",
            "compile_status": compiled.get("status"),
            "interpretation_kind": validation.get("interpretation_kind") or compiled.get("status"),
            "proposal": compiled.get("proposal"),
            "preview": compiled.get("preview") or {},
            "validation": validation,
            "hash": compiled.get("hash"),
            "capabilities_available": caps_brief,
            "capabilities_used": validation.get("capabilities_used") or [],
            "clarifying_questions": validation.get("clarifying_questions")
            or (compiled.get("preview") or {}).get("clarifying_questions")
            or [],
            "note": compiled.get("note"),
            "compiled": compiled,
        }

    provider = provider_configured()
    if provider.get("mode") != "llm_available":
        return _error_pack(text, caps_brief, "LLM no configurado (falta API key)")

    registry = build_demo_handlers(scenario)
    gateway = ToolGateway(registry, max_calls=8)
    gateway.execute("list_domain_capabilities", {})
    from flowiq_core.agent.investigator import investigate_with_llm

    prompt = (
        "Sos el investigador de FlowIQ. El ingeniero propuso esta estrategia:\n"
        f"«{text}»\n\n"
        "1) Consultá list_domain_capabilities si hace falta.\n"
        "2) OBLIGATORIO: llamá compile_strategy_proposal con el texto o una reformulación tipada.\n"
        "3) Si es ambigua, no inventes: pedí aclaración.\n"
        "4) No ejecutes evaluate todavía.\n"
    )
    llm_out = investigate_with_llm(prompt, registry, gateway)
    llm_meta = {
        "used": True,
        "status": llm_out.get("llm_status"),
        "mode": llm_out.get("mode"),
        "tools_used": llm_out.get("tools_used") or [],
        "answer": (llm_out.get("answer") or "")[:800],
    }
    if llm_out.get("llm_status") != "OK":
        err = llm_out.get("llm_error") or llm_out.get("llm_block_reason") or llm_out.get("llm_status") or "llm_failed"
        return _error_pack(text, caps_brief, str(err), llm_meta)

    extracted = _extract_compile_from_tools(llm_out.get("tool_results") or [])
    if extracted is None:
        # Último intento: el LLM debió llamar compile; si no, ERROR (no usar heurística silenciosa)
        return _error_pack(
            text,
            caps_brief,
            "El LLM no devolvió compile_strategy_proposal usable",
            llm_meta,
        )

    compiled = extracted
    compiled.pop("belief_obj", None)
    validation = compiled.get("validation") or {}
    kind = validation.get("interpretation_kind") or compiled.get("status")
    preview = compiled.get("preview") or {}
    return {
        "interpreter": "llm_investigator+compiler",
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
        "note": compiled.get("note") or (llm_meta.get("answer") or "")[:240],
        "compiled": compiled,
    }
