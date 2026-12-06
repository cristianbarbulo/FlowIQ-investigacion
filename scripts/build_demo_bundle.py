"""Regenera demo/precomputed/demo_bundle.json desde el laboratorio V3."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from adapters.sources import list_sources
from experiments.run_lab_v3 import T_DIAG, build_memory, observe, prospective_replay, replay
from experiments.scenarios_v2 import scenario
from flowiq_core.economics import opportunity_net_benefit
from flowiq_core.experience import applicability
from flowiq_core.improvement import apply_opportunity, diagnose_flowiq
from flowiq_core.scoring import evidence_quality, score_from_metrics
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "precomputed"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> None:
    rows = list(csv.DictReader((ROOT / "results/v3/eval_all.csv").open()))
    summary = list(csv.DictReader((ROOT / "results/v3/summary_eval.csv").open()))
    verdict = json.loads((ROOT / "results/v3/verdict_v3.json").read_text())
    cal = json.loads((ROOT / "data/calibration/vm_distributions_v3.json").read_text())
    mem = build_memory()
    belief0 = OperationalBelief(unload_h=0.5)
    demo_ids = {"A_mejora": 0, "B_incompatible": 3, "C_sin_mejora": 17}
    packages: dict = {}
    for did, sid in demo_ids.items():
        sc = scenario(sid)
        sim = observe(sc, belief0)
        obs = sim.observations_as_of(T_DIAG)
        opp = diagnose_flowiq(obs, belief0, mem)
        belief1 = apply_opportunity(belief0, opp)
        # Cifras de demo = prospectivas (t_diag). Retrospectiva solo como histórico.
        before = prospective_replay(sc, belief0, belief0, 0.0)
        after = prospective_replay(sc, belief0, belief1, opp.implement_cost_usd)
        before_retro = replay(sc, belief0, 0.0)
        after_retro = replay(sc, belief1, opp.implement_cost_usd)
        current = {
            "material": "sand",
            "duration_h": abs(opp.deviation) if opp.deviation == opp.deviation else 0.5,
            "n_active_sets": 3,
            "depot_stock_total": 9999,
            "min_stock_required": 1,
            "pad_storage_t": 400.0,
            "kind": (opp.hypotheses or ["unknown"])[0],
        }
        exps = []
        for e in mem.items:
            ok, why = applicability(e, current)
            if "obsolete" in e.tags:
                ok, why = False, "obsolete"
            if "incompatible" in e.tags:
                ok, why = False, "tagged_incompatible"
            exps.append(
                {
                    "id": e.id,
                    "decision": e.decision,
                    "material": e.context.get("material"),
                    "applicable": ok,
                    "reason": why,
                    "tags": e.tags,
                }
            )
        econ = opportunity_net_benefit(
            before["cost_prospective_usd"],
            after["cost_prospective_usd"] - opp.implement_cost_usd,
            opp.implement_cost_usd,
        )
        econ["replay_mode"] = "prospective_belief_change_at"
        econ["t_change"] = T_DIAG
        econ_retro = opportunity_net_benefit(
            before_retro["cost_with_pending_usd"],
            after_retro["cost_with_pending_usd"] - opp.implement_cost_usd,
            opp.implement_cost_usd,
        )
        econ_retro["replay_mode"] = "retrospective_from_t0_historical_only"
        packages[did] = {
            "demo_id": did,
            "lab_scenario_id": sid,
            "family": sc["true_world"].label_family,
            "mechanism": sc["true_world"].mechanism,
            "classification_env": "LABORATORIO — SIMULATED + REAL_PUBLIC calibration",
            "belief_before": {"unload_h": belief0.unload_h, "unload_night_h": belief0.unload_night_h},
            "belief_after": {"unload_h": belief1.unload_h, "unload_night_h": belief1.unload_night_h},
            "opportunity": opp.to_dict(),
            "unload_events_sample": obs.unload_events[:12],
            "n_unload_events_as_of_tdiag": len(obs.unload_events),
            "before": before,
            "after": after,
            "economics": econ,
            "economics_retrospective_historical": econ_retro,
            "score_before": score_from_metrics(before, before["cost_prospective_usd"]),
            "score_after": score_from_metrics(after, before["cost_prospective_usd"]),
            "evidence_quality": evidence_quality(len(obs.unload_events), 4, 6),
            "experiences": exps,
            "solver": {
                "name": "OR-Tools CP-SAT",
                "calls_before": before["solver_calls"],
                "calls_after": after["solver_calls"],
                "last_status_after": after["last_solver_status"],
                "note": "Mismo optimizador; replay prospectivo desde t_diag; solo cambia OperationalBelief",
            },
            "lab_row_E": next(r for r in rows if r["scenario"] == str(sid) and r["method"] == "E_flowiq"),
            "lab_row_A": next(r for r in rows if r["scenario"] == str(sid) and r["method"] == "A_original"),
        }
    payload = {
        "sources": list_sources(),
        "calibration": {
            "arena_p50_tn_per_stage": cal["arena_tn_per_stage"]["p50"],
            "n_calibration": cal["n_calibration"],
            "sha256": cal["sha256"],
            "classification": "DERIVED from REAL_PUBLIC",
            "limitation": cal["limitations"],
        },
        "research_summary": summary,
        "verdict": verdict,
        "scenarios": packages,
    }
    path = OUT / "demo_bundle.json"
    path.write_text(json.dumps(payload, indent=2, default=str))
    print("wrote", path)


if __name__ == "__main__":
    main()
