"""Compara perfiles simulados sobre el mismo escenario con el mismo OR-Tools."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.run_lab_v3 import T_DIAG, build_memory, observe, prospective_replay
from experiments.scenarios_v2 import scenario
from flowiq_core.criteria import (
    belief_from_profile_case,
    compare_strategies,
    profile_operational_levers,
    propose_for_profile,
    score_strategy,
    simulated_profiles,
)
from flowiq_core.improvement import apply_opportunity
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "v3" / "criteria_compare"


def run_scenario(lab_id: int, demo_id: str) -> dict:
    sc = scenario(lab_id)
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    sim = observe(sc, belief0)
    obs = sim.observations_as_of(T_DIAG)
    profiles = simulated_profiles()
    runs = []
    # Counterfactual operativo desde t=0 (t_diag tarde deja unload inerte).
    base_metrics = prospective_replay(sc, belief0, belief0, 0.0, t_change=0.0)
    ref_cost = base_metrics["cost_prospective_usd"]

    for p in profiles:
        opp, reasoning = propose_for_profile(p, obs, belief0, memory)
        belief_u = apply_opportunity(belief0, opp)
        levers = profile_operational_levers(p)
        belief1 = belief_from_profile_case(
            belief_u,
            belief_u.unload_h,
            belief_u.unload_night_h,
            levers,
        )
        changed = bool(opp.proposed_change) or any(
            [
                belief1.discharge_positions != 2,
                belief1.stagger_min_gap_h is not None,
                belief1.inventory_safety_stages is not None,
                belief1.congestion_per_truck_h is not None,
                bool(belief1.crew_capacity_windows),
                belief1.unload_h != belief0.unload_h,
                belief1.unload_night_h != belief0.unload_night_h,
            ]
        )
        impl = 2000.0 if changed else 0.0
        metrics = prospective_replay(sc, belief0, belief1, impl, t_change=0.0)
        score = score_strategy(metrics, p, ref_cost=ref_cost)
        stops = []
        if opp.proposed_change or levers:
            stops = [
                "Si el material deja de ser arena",
                "Si la desviación observada cae bajo el umbral del perfil",
                "Si aparecen restricciones duras violadas en replay",
                "Si una estrategia posterior demuestra mejor utilidad bajo el mismo objetivo",
            ]
        runs.append(
            {
                "profile_id": p.profile_id,
                "label": p.label,
                "classification_profile": p.classification,
                "disclaimer": p.disclaimer,
                "opportunity": opp.to_dict(),
                "reasoning": reasoning,
                "belief_after": {
                    "unload_h": belief1.unload_h,
                    "unload_night_h": belief1.unload_night_h,
                    "discharge_positions": belief1.discharge_positions,
                    "stagger_min_gap_h": belief1.stagger_min_gap_h,
                    "inventory_safety_stages": belief1.inventory_safety_stages,
                    "congestion_per_truck_h": belief1.congestion_per_truck_h,
                    "crew_capacity_windows": belief1.crew_capacity_windows,
                },
                "case_params": {
                    "unload_h": belief1.unload_h,
                    "unload_night_h": belief1.unload_night_h,
                    **levers,
                },
                "metrics": metrics,
                "score": score,
                "applicability_conditions": {
                    "material": "sand",
                    "objective": p.primary_objective,
                    "model_version": "v3",
                },
                "stops_being_applicable_when": stops,
                "new_knowledge": {
                    "positive": bool(opp.proposed_change),
                    "negative_or_abstention": not bool(opp.proposed_change),
                    "strategy": opp.proposed_change or {"action": "keep_model"},
                },
            }
        )

    comparison = compare_strategies(runs)
    # mejora potencial futura vs baseline (prospectiva)
    best_cost = min(r["metrics"]["cost_prospective_usd"] for r in runs)
    potential = {
        "baseline_cost": ref_cost,
        "best_strategy_cost": best_cost,
        "potential_improvement_usd": ref_cost - best_cost,
        "potential_improvement_pct": (ref_cost - best_cost) / max(ref_cost, 1.0),
        "classification": "VALIDATED_EXPERIMENTAL",
        "replay_mode": "operative_counterfactual_from_t0",
        "t_change": 0.0,
    }
    return {
        "demo_id": demo_id,
        "lab_scenario_id": lab_id,
        "family": sc["true_world"].label_family,
        "mechanism_hidden_from_profiles": True,
        "shared_observation_n": len(obs.unload_events),
        "optimizer": "OR-Tools CP-SAT (mismo para todos)",
        "replay_mode": "operative_counterfactual_from_t0",
        "baseline": base_metrics,
        "profiles": [p.to_dict() for p in profiles],
        "runs": runs,
        "comparison": comparison,
        "future_decision_potential": potential,
        "answers": {
            "1_shared_information": comparison["shared_information"],
            "2_different_criteria": [
                {
                    "profile_id": r["profile_id"],
                    "objective": r["reasoning"]["criterion"]["primary_objective"],
                    "weights": r["reasoning"]["criterion"]["weights"],
                    "threshold": r["reasoning"]["criterion"]["min_deviation_to_act"],
                }
                for r in runs
            ],
            "3_strategies": [
                {"profile_id": r["profile_id"], "strategy": r["opportunity"].get("proposed_change") or "keep_model"}
                for r in runs
            ],
            "4_results": [
                {
                    "profile_id": r["profile_id"],
                    "cost_with_pending_usd": r["metrics"]["cost_with_pending_usd"],
                    "cost_prospective_usd": r["metrics"]["cost_prospective_usd"],
                    "set_idle_h": r["metrics"]["set_idle_h"],
                    "stages_pending": r["metrics"]["stages_pending"],
                    "solver_calls": r["metrics"]["solver_calls"],
                }
                for r in runs
            ],
            "5_constraints": [
                {
                    "profile_id": r["profile_id"],
                    "hard": r["reasoning"]["hard_constraints"],
                    "respected": r["score"]["constraints_ok"],
                }
                for r in runs
            ],
            "6_new_knowledge": [r["new_knowledge"] | {"profile_id": r["profile_id"]} for r in runs],
            "7_worth_investigating": comparison["recommend_investigate"],
            "8_stops_applicable": [
                {"profile_id": r["profile_id"], "when": r["stops_being_applicable_when"]} for r in runs
            ],
            "9_future_improvement": potential,
            "10_collective_memory": comparison["collective_memory_candidates"],
        },
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    demos = {"A_mejora": 0, "B_incompatible": 3, "C_sin_mejora": 17}
    bundle = {}
    for did, sid in demos.items():
        print("criteria compare", did, flush=True)
        bundle[did] = run_scenario(sid, did)
        (OUT / f"{did}.json").write_text(json.dumps(bundle[did], indent=2, default=str))
    (OUT / "all.json").write_text(json.dumps(bundle, indent=2, default=str))
    # resumen
    summary = {
        did: {
            "best_cost": v["comparison"]["best_by_cost"],
            "best_continuity": v["comparison"]["best_by_continuity"],
            "tradeoffs": v["comparison"]["tradeoffs"],
            "potential_pct": v["future_decision_potential"]["potential_improvement_pct"],
        }
        for did, v in bundle.items()
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
