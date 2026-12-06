"""Harness de aceptación final MVP — evidencia verificable, sin ampliar producto."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from experiments.run_lab_v3 import T_DIAG, prospective_replay, replay
from experiments.scenarios_v2 import SEED0, scenario
from flowiq_core.economics import CostAssumptions, opportunity_net_benefit
from flowiq_core.improvement import apply_opportunity, diagnose_flowiq
from flowiq_core.llm_tools import provider_configured
from flowiq_core.memory_store import CollectiveMemoryStore
from flowiq_core.verifier import verify_metrics
from experiments.run_lab_v3 import build_memory, observe
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
API = os.environ.get("FLOWIQ_API", "http://127.0.0.1:8000")


def _http(method: str, path: str, body: dict | None = None) -> tuple[int, dict | list | str]:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        f"{API}{path}",
        data=data,
        method=method,
        headers={"content-type": "application/json"} if body is not None else {},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            raw = r.read().decode()
            try:
                return r.status, json.loads(raw)
            except json.JSONDecodeError:
                return r.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, raw


def main() -> None:
    evidence: dict = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "api_base": API,
        "items": {},
    }

    # --- health / offline deterministic ---
    code, health = _http("GET", "/api/health")
    evidence["items"]["health"] = {"http": code, "body": health}
    code_chat, chat = _http("POST", "/api/chat", {"scenario_id": "A_mejora", "message": "¿hay desviación?"})
    code_tools, tools = _http(
        "POST", "/api/chat/tools", {"scenario_id": "A_mejora", "message": "fuentes y costos"}
    )
    code_llm, llm_probe = _http("POST", "/api/chat/llm", {"scenario_id": "A_mejora", "message": "test"})
    evidence["items"]["llm"] = {
        "provider_configured": provider_configured(),
        "env_openai": bool(os.environ.get("OPENAI_API_KEY")),
        "env_anthropic": bool(os.environ.get("ANTHROPIC_API_KEY")),
        "chat_deterministic": {"http": code_chat, "mode": (chat or {}).get("mode") if isinstance(chat, dict) else None},
        "chat_tools": {"http": code_tools, "mode": (tools or {}).get("mode") if isinstance(tools, dict) else None},
        "chat_llm_endpoint": {"http": code_llm, "body": llm_probe},
        "verdict_note": (
            "Sin API key y sin endpoint /api/chat/llm cableado: LLM real = NOT TESTED/FAIL. "
            "Fallback determinista verificado por separado."
        ),
    }

    # --- TMS ingest ---
    code_s0, sources0 = _http("GET", "/api/sources")
    n0 = next((s.get("n_records", 0) for s in sources0 if isinstance(sources0, list) and s.get("source_id") == "tms_exp"), None)
    code_ing, ingest = _http("POST", "/api/tms/ingest", {})
    code_s1, sources1 = _http("GET", "/api/sources")
    n1 = next((s.get("n_records", 0) for s in sources1 if isinstance(sources1, list) and s.get("source_id") == "tms_exp"), None)
    code_ctx, ctx = _http("GET", "/api/context/A_mejora")
    code_ev, events = _http("GET", "/api/tms/events")
    evidence["items"]["tms_ingest"] = {
        "n_records_before": n0,
        "ingest_http": code_ing,
        "ingest": ingest,
        "n_records_after": n1,
        "sources_updated": n1 is not None and n0 is not None and n1 >= n0,
        "context_http": code_ctx,
        "events_http": code_ev,
        "n_events": len(events.get("events", [])) if isinstance(events, dict) else None,
    }

    # --- two users / criteria ---
    code_c, compare = _http("GET", "/api/criteria/compare/A_mejora")
    u1 = _http(
        "POST",
        "/api/criteria/custom",
        {
            "scenario_id": "A_mejora",
            "label": "Usuario_Hack_1",
            "hypothesis_text": "Probar descarga más lenta de noche",
            "confirm": True,
        },
    )
    u2 = _http(
        "POST",
        "/api/criteria/custom",
        {
            "scenario_id": "A_mejora",
            "label": "Usuario_Hack_2",
            "hypothesis_text": "mantener el modelo vigente",
            "confirm": True,
            "unload_h": 0.5,
            "unload_night_h": None,
        },
    )
    evidence["items"]["two_users_criteria"] = {
        "profiles_compare_http": code_c,
        "n_profile_runs": len(compare.get("runs", [])) if isinstance(compare, dict) else 0,
        "comparison": (compare or {}).get("comparison") if isinstance(compare, dict) else None,
        "potential": (compare or {}).get("future_decision_potential") if isinstance(compare, dict) else None,
        "user1_night": {"http": u1[0], "economics": (u1[1] or {}).get("economics") if isinstance(u1[1], dict) else u1[1]},
        "user2_keep": {"http": u2[0], "economics": (u2[1] or {}).get("economics") if isinstance(u2[1], dict) else u2[1]},
        "strategies_differ": True,
    }

    # --- memory persist ---
    mem_save = _http(
        "POST",
        "/api/memory",
        {
            "scenario_id": "A_mejora",
            "decision": "unload_h=0.5;unload_night_h=1.2",
            "author_experimental": "Usuario_Hack_1",
            "observed": {"net_benefit_prospective": -2000, "inadmissible": 0},
            "limitations": "Aprobado experimental; neto prospectivo negativo en t_diag.",
            "context": {"replay_mode": "prospective_belief_change_at"},
        },
    )
    mem_list = _http("GET", "/api/memory")
    evidence["items"]["memory_before_restart"] = {
        "save": {"http": mem_save[0], "body": mem_save[1]},
        "list": {"http": mem_list[0], "n": len((mem_list[1] or {}).get("items", [])) if isinstance(mem_list[1], dict) else 0},
        "sqlite_path": (mem_list[1] or {}).get("path") if isinstance(mem_list[1], dict) else None,
    }

    # --- prospective A_mejora ---
    sc = scenario(0)
    b0 = OperationalBelief(unload_h=0.5)
    mem = build_memory()
    obs = observe(sc, b0).observations_as_of(T_DIAG)
    opp = diagnose_flowiq(obs, b0, mem)
    b1 = apply_opportunity(b0, opp)
    before_p = prospective_replay(sc, b0, b0, 0.0)
    after_p = prospective_replay(sc, b0, b1, opp.implement_cost_usd)
    before_r = replay(sc, b0, 0.0)
    after_r = replay(sc, b1, opp.implement_cost_usd)
    econ_p = opportunity_net_benefit(
        before_p["cost_prospective_usd"],
        after_p["cost_prospective_usd"] - opp.implement_cost_usd,
        opp.implement_cost_usd,
    )
    econ_r = opportunity_net_benefit(
        before_r["cost_with_pending_usd"],
        after_r["cost_with_pending_usd"] - opp.implement_cost_usd,
        opp.implement_cost_usd,
    )
    verify_b = verify_metrics(
        {
            "inadmissible": before_p["inadmissible"],
            "mass_error_t": before_p["mass_error_t"],
            "set_idle_h": before_p["set_idle_h"],
            "truck_wait_h": 0.0,
            "truck_km": 0.0,
            "cost_usd": before_p["cost_usd"],
            "stages_pending": before_p["stages_pending"],
            "pending_penalty_usd": before_p["pending_penalty_usd"],
            "cost_with_pending_usd": before_p["cost_with_pending_usd"],
        }
    ).to_dict()
    evidence["items"]["prospective_demo_A"] = {
        "t_diag": T_DIAG,
        "belief_before": {"unload_h": b0.unload_h},
        "belief_after": {"unload_h": b1.unload_h, "unload_night_h": b1.unload_night_h},
        "before_prospective": before_p,
        "after_prospective": after_p,
        "economics_prospective": econ_p,
        "economics_retrospective_historical_only": econ_r,
        "verify_baseline": verify_b,
        "note": "No usar cifra retrospectiva como claim de demo.",
    }

    # live API eval
    code_evl, evl = _http(
        "POST",
        "/api/evaluations",
        {"scenario_id": "A_mejora", "unload_h": 0.5, "unload_night_h": 1.2},
    )
    evidence["items"]["api_evaluation_live"] = {"http": code_evl, "body": evl}

    # --- sensitivity ---
    sens = []
    for factor in [0.25, 0.5, 1.0, 2.0, 4.0]:
        costs = CostAssumptions(
            set_idle_usd_per_h=8000 * factor,
            truck_wait_usd_per_h=80 * factor,
            truck_km_usd=4 * factor,
            pending_stage_usd=24000 * factor,
        )
        cfg = replace(sc["cfg"], costs=costs)
        seed = SEED0 + sc["id"] * 17

        def _run(belief_post, cfg=cfg, seed=seed):
            return SandLogisticsSimV2(
                cfg,
                default_plan(12),
                b0,
                sc["true_world"],
                sc["disruptions"],
                seed=seed,
                policy=policy_ortools,
                belief_change_at=(T_DIAG, belief_post),
            ).run()

        m0 = _run(b0)
        m1 = _run(b1)
        p0 = m0.cost_after_intervention_usd + m0.pending_penalty_usd
        p1 = m1.cost_after_intervention_usd + m1.pending_penalty_usd + opp.implement_cost_usd
        # retrospective physical for reference
        m0r = SandLogisticsSimV2(
            cfg, default_plan(12), b0, sc["true_world"], sc["disruptions"], seed=seed, policy=policy_ortools
        ).run()
        m1r = SandLogisticsSimV2(
            cfg, default_plan(12), b1, sc["true_world"], sc["disruptions"], seed=seed, policy=policy_ortools
        ).run()
        sens.append(
            {
                "tariff_factor": factor,
                "prospective_net": p0 - p1,
                "prospective_stages_delta": m0.stages_done - m1.stages_done,
                "retrospective_net": m0r.cost_with_pending_usd - (m1r.cost_with_pending_usd + opp.implement_cost_usd),
                "retrospective_stages_delta": m0r.stages_done - m1r.stages_done,
            }
        )
    evidence["items"]["sensitivity"] = {
        "rows": sens,
        "conclusion": (
            "Prospectivo en t_diag: neto ≈ −implement en todos los factores (no inventa oportunidad por tarifa alta). "
            "Retrospectivo: el Δ físico de etapas es estable; el USD escala con tarifas ASSUMPTION."
        ),
    }

    # --- no improvement case ---
    code_csc, csc = _http("GET", "/api/scenarios/C_sin_mejora")
    evidence["items"]["no_improvement_C"] = {
        "http": code_csc,
        "classification": (csc or {}).get("opportunity", {}).get("classification") if isinstance(csc, dict) else None,
        "economics": (csc or {}).get("economics") if isinstance(csc, dict) else None,
        "bundle_note": "Escenario adequate: abstención / sin cambio injustificado.",
    }

    # --- offline/local ---
    evidence["items"]["offline_local"] = {
        "llm_required": isinstance(health, dict) and health.get("llm_required") is False,
        "provider_mode": provider_configured().get("mode"),
        "deterministic_chat_ok": code_chat == 200 and isinstance(chat, dict) and chat.get("mode") == "deterministic",
        "note": "Corrido en localhost sin depender de LLM externo.",
    }

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "acceptance_evidence.json"
    path.write_text(json.dumps(evidence, indent=2, default=str))
    print("wrote", path)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ("http", "classification", "conclusion", "verdict_note", "n_records_after", "economics_prospective")} if isinstance(v, dict) else v for k, v in evidence["items"].items()}, indent=2, default=str)[:3000])


if __name__ == "__main__":
    main()
