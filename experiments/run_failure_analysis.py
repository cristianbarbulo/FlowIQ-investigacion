"""Análisis de fallos E vs C en evaluación V3 + revalidación en held-out."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from experiments.run_lab_v3 import T_DIAG, build_memory, observe, replay, _belief_changed
from experiments.scenarios_heldout import heldout_scenario
from experiments.scenarios_v2 import scenario
from flowiq_core.improvement import (
    apply_opportunity,
    diagnose_events,
    diagnose_flowiq,
)
from flowiq_core.verifier import verify_metrics
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
OUT.mkdir(parents=True, exist_ok=True)


def analyze_v3_eval_failures() -> list[dict]:
    rows = list(csv.DictReader((ROOT / "results/v3/eval_all.csv").open()))
    by: dict = {}
    for r in rows:
        if r["split"] != "eval":
            continue
        by.setdefault(r["scenario"], {})[r["method"]] = r
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    reports = []
    for sid, m in sorted(by.items(), key=lambda x: int(x[0])):
        e, c = m.get("E_flowiq"), m.get("C_events")
        if not (e and c and e["detect_ok"] == "0" and c["detect_ok"] == "1"):
            continue
        sc = scenario(int(sid))
        sim = observe(sc, belief0)
        obs = sim.observations_as_of(T_DIAG)
        opp_c = diagnose_events(obs, belief0)
        opp_e = diagnose_flowiq(obs, belief0, memory)
        reports.append(
            {
                "scenario": int(sid),
                "family": sc["true_world"].label_family,
                "mechanism": sc["true_world"].mechanism,
                "available_n_unload": len(obs.unload_events),
                "C": {
                    "classification": opp_c.classification,
                    "change": opp_c.proposed_change,
                    "hypotheses": opp_c.hypotheses,
                    "reasons": opp_c.reasons,
                },
                "E": {
                    "classification": opp_e.classification,
                    "change": opp_e.proposed_change,
                    "hypotheses": opp_e.hypotheses,
                    "reasons": opp_e.reasons,
                    "related": opp_e.related_experiences,
                },
                "root_cause_hypothesis": (
                    "E anulaba cambios por patrón (congestión/turno) cuando |mean-belief|<0.15; "
                    "corrección híbrida: conservar patrón de C; memoria solo complementa."
                ),
                "note": "Caso de evaluación V3 YA REVELADO — no usar como validación independiente post-fix.",
            }
        )
    (OUT / "failure_cases_v3_eval.json").write_text(json.dumps(reports, indent=2))
    return reports


def prospective_pair(sc: dict, belief0: OperationalBelief, belief1: OperationalBelief) -> dict:
    t = sc.get("t_diag", T_DIAG)
    base = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief0,
        sc["true_world"],
        sc["disruptions"],
        seed=20261206 + hash(str(sc["id"])) % 10000,
        policy=policy_ortools,
        belief_change_at=(t, belief0),
    ).run()
    alt = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief0,
        sc["true_world"],
        sc["disruptions"],
        seed=20261206 + hash(str(sc["id"])) % 10000,
        policy=policy_ortools,
        belief_change_at=(t, belief1),
    ).run()
    return {
        "baseline_after": base.cost_after_intervention_usd + base.pending_penalty_usd,
        "alternative_after": alt.cost_after_intervention_usd + alt.pending_penalty_usd,
        "baseline_full": base.cost_with_pending_usd,
        "alternative_full": alt.cost_with_pending_usd,
        "pending_base": base.stages_pending,
        "pending_alt": alt.stages_pending,
        "verify_base": verify_metrics(
            {
                "inadmissible": base.inadmissible,
                "mass_error_t": base.mass_balance_error_t,
                "set_idle_h": base.set_idle_h,
                "truck_wait_h": base.truck_wait_h,
                "truck_km": base.truck_km,
                "cost_usd": base.cost_usd,
                "stages_pending": base.stages_pending,
                "pending_penalty_usd": base.pending_penalty_usd,
                "cost_with_pending_usd": base.cost_with_pending_usd,
            }
        ).to_dict(),
    }


def run_heldout() -> list[dict]:
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    rows = []
    for i in range(12):
        sc = heldout_scenario(i)
        # observation phase without intervention metric
        sim = observe(sc, belief0)
        obs = sim.observations_as_of(T_DIAG)
        for name, diag in (
            ("C_events", lambda: diagnose_events(obs, belief0)),
            ("E_flowiq", lambda: diagnose_flowiq(obs, belief0, memory)),
        ):
            opp = diag()
            b1 = apply_opportunity(belief0, opp)
            changed = int(_belief_changed(belief0, b1))
            fam = sc["true_world"].label_family
            if fam == "wrong_assumption":
                detect_ok = int(changed == 1)
            elif fam == "adequate":
                detect_ok = int(changed == 0)
            else:
                detect_ok = int(changed == 0)
            # prospective replay
            sc_seed = {
                **sc,
                "id": sc["id"],
            }
            # use deterministic seed from heldout
            from experiments.scenarios_heldout import SEED_H

            def _run(belief_post):
                return SandLogisticsSimV2(
                    sc["cfg"],
                    default_plan(12),
                    belief0,
                    sc["true_world"],
                    sc["disruptions"],
                    seed=SEED_H + i * 17,
                    policy=policy_ortools,
                    belief_change_at=(T_DIAG, belief_post),
                ).run()

            m0 = _run(belief0)
            m1 = _run(b1)
            rows.append(
                {
                    "scenario": sc.get("label", sc["id"]),
                    "family": fam,
                    "mechanism": sc["true_world"].mechanism,
                    "method": name,
                    "changed": changed,
                    "detect_ok": detect_ok,
                    "false_positive": int(changed == 1 and fam == "adequate"),
                    "classification": opp.classification,
                    "cost_full": m1.cost_with_pending_usd + (opp.implement_cost_usd if changed else 0),
                    "cost_prospective_after": m1.cost_after_intervention_usd
                    + m1.pending_penalty_usd
                    + (opp.implement_cost_usd if changed else 0),
                    "cost_prospective_base": m0.cost_after_intervention_usd + m0.pending_penalty_usd,
                    "solver_calls": m1.solver_calls,
                }
            )
        print("heldout", sc["id"], sc["true_world"].mechanism, flush=True)
    path = OUT / "heldout_eval.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    # summary
    summary = {}
    for method in ("C_events", "E_flowiq"):
        sub = [r for r in rows if r["method"] == method]
        summary[method] = {
            "n": len(sub),
            "detect_ok_rate": sum(r["detect_ok"] for r in sub) / len(sub),
            "false_positive_rate": sum(r["false_positive"] for r in sub) / len(sub),
        }
    (OUT / "heldout_summary.json").write_text(json.dumps(summary, indent=2))
    return rows


def main() -> None:
    fails = analyze_v3_eval_failures()
    print("failures documented", len(fails))
    rows = run_heldout()
    print("heldout rows", len(rows))
    print(json.dumps(json.loads((OUT / "heldout_summary.json").read_text()), indent=2))


if __name__ == "__main__":
    main()
