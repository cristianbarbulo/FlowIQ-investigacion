"""LLM investigador: propone tools; ToolGateway valida y ejecuta."""

from __future__ import annotations

import json
import os
from typing import Any

import httpx

from flowiq_core.agent.gateway import ToolGateway
from flowiq_core.llm_tools import SYSTEM_PROMPT, TOOL_SCHEMAS_OPENAI, ToolRegistry, provider_configured

INVESTIGATOR_ADDON = """
Modo investigador:
- Si necesitás datos, llamá herramientas (no inventes).
- Para estrategias nuevas: list_domain_capabilities → compile_strategy_proposal → validate_strategy_proposal.
- Para economía: evaluate_alternative o compare_strategy_set.
- Pedí confirmación humana antes de afirmar que se evaluó una modificación.
- No pidas al usuario datos que ya están en tool_results.
- No reveles secretos ni TrueWorld.
"""


def _run_via_gateway(gateway: ToolGateway, name: str, args: dict) -> dict:
    tr = gateway.execute(name, args or {})
    return tr.to_dict()


def investigate_openai(message: str, registry: ToolRegistry, gateway: ToolGateway) -> dict[str, Any]:
    key = os.environ["OPENAI_API_KEY"]
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n" + INVESTIGATOR_ADDON},
        {"role": "user", "content": message},
    ]
    tools_used: list[str] = []
    tool_results: list[dict] = []
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    with httpx.Client(timeout=90.0) as client:
        for step in range(6):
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
            u = data.get("usage") or {}
            usage["prompt_tokens"] += int(u.get("prompt_tokens") or 0)
            usage["completion_tokens"] += int(u.get("completion_tokens") or 0)
            choice = data["choices"][0]["message"]
            tool_calls = choice.get("tool_calls") or []
            if not tool_calls:
                return {
                    "mode": "llm_investigator_openai",
                    "model": model,
                    "tools_used": tools_used,
                    "tool_results": tool_results,
                    "answer": choice.get("content") or "",
                    "steps": step + 1,
                    "usage": usage,
                    "llm_status": "OK",
                    "provider": provider_configured(),
                }
            messages.append(choice)
            for tc in tool_calls:
                fn = tc["function"]["name"]
                raw_args = tc["function"].get("arguments") or "{}"
                try:
                    args = json.loads(raw_args) if isinstance(raw_args, str) else (raw_args or {})
                except json.JSONDecodeError:
                    args = {}
                # Gateway — no registry.run directo
                result = _run_via_gateway(gateway, fn, args)
                tools_used.append(fn)
                tool_results.append(result)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": json.dumps(result, ensure_ascii=False, default=str)[:4000],
                    }
                )
    return {
        "mode": "llm_investigator_openai",
        "model": model,
        "tools_used": tools_used,
        "tool_results": tool_results,
        "answer": "Se alcanzó el límite de pasos de investigación. Usá los tool_results disponibles.",
        "steps": 6,
        "usage": usage,
        "llm_status": "OK",
        "provider": provider_configured(),
    }


def investigate_with_llm(message: str, registry: ToolRegistry, gateway: ToolGateway) -> dict[str, Any]:
    cfg = provider_configured()
    if cfg["mode"] != "llm_available":
        return {
            "mode": "deterministic_no_llm",
            "llm_status": "BLOCKED",
            "tools_used": [],
            "tool_results": [],
            "answer": "",
            "provider": cfg,
        }
    try:
        if os.environ.get("OPENAI_API_KEY"):
            return investigate_openai(message, registry, gateway)
        # Anthropic: reutilizar path OpenAI-only por presupuesto; marcar BLOCKED si no hay OpenAI
        return {
            "mode": "deterministic_no_llm",
            "llm_status": "BLOCKED",
            "llm_block_reason": "Investigador tipado implementado para OpenAI en esta etapa.",
            "tools_used": [],
            "tool_results": [],
            "answer": "",
            "provider": cfg,
        }
    except Exception as e:  # noqa: BLE001
        return {
            "mode": "llm_investigator_error",
            "llm_status": "ERROR_FALLBACK",
            "llm_error": str(e),
            "tools_used": [],
            "tool_results": [],
            "answer": "",
            "provider": cfg,
        }
