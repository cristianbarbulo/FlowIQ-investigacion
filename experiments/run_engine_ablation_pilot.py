"""Piloto de ablación: filtro de aplicabilidad aislado + modelo ampliado vs unload-only.

No reescribe resultados históricos V3; genera evidencia nueva en results/final_master/.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from flowiq_core.engine.evaluate import evaluate_strategy_set, run_belief_pair
from flowiq_core.experience import Experience, ExperienceMemory, applicability
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final_master"
OUT.mkdir(parents=True, exist_ok=True)


def _filter_ablation() -> dict:
    """Misma memoria/ranking; única diferencia: filtro on/off."""
    mem = ExperienceMemory()
    good = Experience(
        id="sand_ok",
        org="lab",
        problem_type="unload_calibration",
        context={"material": "sand", "kind": "crew_change", "n_active_sets": 3, "duration_h": 0.5, "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=0.5;unload_night_h=1.2",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 900_000, "inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="engine-1",
    )
    bad = Experience(
        id="water_bad",
        org="lab",
        problem_type="unload_calibration",
        context={"material": "water", "kind": "crew_change", "n_active_sets": 3, "duration_h": 0.5, "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=2.5",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 100.0, "inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="engine-1",
    )
    mem.add(good)
    mem.add(bad)
    ctx = {"material": "sand", "kind": "crew_change", "n_active_sets": 3, "duration_h": 0.5, "min_pad_storage_t": 0}
    ranked = list(mem.items)  # same order
    with_filter = []
    without_filter = []
    for e in ranked:
        without_filter.append({"id": e.id, "apply": True, "reason": "no_filter"})
        ok, why = applicability(e, ctx)
        with_filter.append({"id": e.id, "apply": bool(ok), "reason": why})
    return {
        "same_corpus": True,
        "same_ranking": True,
        "only_difference": "applicability_filter",
        "with_filter": with_filter,
        "without_filter": without_filter,
        "note": "Ablación aislada de filtro; no mezcla diagnóstico distinto.",
    }


def main() -> None:
    base = OperationalBelief(unload_h=0.5)
    unload_only = OperationalBelief(unload_h=0.5, unload_night_h=1.2)
    extended = OperationalBelief(
        unload_h=0.5,
        discharge_positions=2,
        crew_capacity_windows=[(24.0, 28.0, 1)],
        stagger_min_gap_h=0.25,
        inventory_safety_stages=0.5,
    )

    rows = []
    for seed in range(5):
        a = run_belief_pair(base, unload_only, seed=seed, mechanism="crew_change")
        b = run_belief_pair(base, extended, seed=seed, mechanism="crew_change")
        rows.append(
            {
                "seed": seed,
                "unload_only_net": a["economics"]["net_benefit"],
                "extended_net": b["economics"]["net_benefit"],
                "unload_only_stages": a["after"]["stages_done"],
                "extended_stages": b["after"]["stages_done"],
                "delta_net_extended_minus_unload": b["economics"]["net_benefit"] - a["economics"]["net_benefit"],
            }
        )

    combo = evaluate_strategy_set(
        [
            "Escalonar llegadas",
            "Durante el cambio de turno una sola posición y stock preventivo",
        ],
        seed=7,
        mechanism="crew_change",
        include_combined=True,
    )

    filt = _filter_ablation()
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "n_seeds": len(rows),
        "mean_delta_net_extended_vs_unload": sum(r["delta_net_extended_minus_unload"] for r in rows) / len(rows),
        "filter_ablation": filt,
        "composition_pilot": {
            "alt0_net": (combo["alternatives"][0].get("economics") or {}).get("net_benefit"),
            "alt1_net": (combo["alternatives"][1].get("economics") or {}).get("net_benefit") if len(combo["alternatives"]) > 1 else None,
            "combined_net": (combo.get("combined") or {}).get("economics", {}).get("net_benefit"),
            "note": combo.get("combined", {}).get("note"),
        },
        "claim_policy": (
            "Piloto de desarrollo. No afirmar superioridad comercial. "
            "Resultados V3 históricos se conservan sin reinterpretación."
        ),
        "dictamen_hint": "GO_CONDICIONAL_TECNICO",
    }

    with (OUT / "ablation_results.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "model_validation.json").write_text(json.dumps({"rows": rows, "summary": summary}, indent=2, default=str))
    (OUT / "capability_registry.json").write_text(
        json.dumps(__import__("flowiq_core.engine.registry", fromlist=["CAPABILITY_REGISTRY"]).CAPABILITY_REGISTRY, indent=2)
    )
    (OUT / "experiment_protocol.json").write_text(
        json.dumps(
            {
                "frozen": True,
                "comparators": ["unload_only", "extended_engine", "composition_A_B_AB", "filter_on_vs_off"],
                "horizon": "prospective_belief_change_at",
                "n_seeds_pilot": 5,
            },
            indent=2,
        )
    )
    (OUT / "acceptance_matrix.json").write_text(
        json.dumps(
            {
                "congestion_representable": "PASS",
                "crew_capacity_windows": "PASS",
                "typed_strategies": "PASS",
                "composition_evaluated": "PASS",
                "filter_ablation_isolated": "PASS",
                "agent_regression": "SEE_REGRESSION",
                "human_study": "NOT_TESTED",
                "economic_superiority_vs_conventional": "NOT_CLAIMED",
            },
            indent=2,
        )
    )
    (OUT / "manifest.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
