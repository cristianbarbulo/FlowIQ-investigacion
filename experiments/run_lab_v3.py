"""Laboratorio V3 — mismo optimizador OR-Tools antes/después del cambio de belief.

Corrige §7.1: CP-SAT se invoca en policy_ortools para todos los métodos A–F.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from experiments.scenarios_v2 import SEED0, scenario
from flowiq_core.experience import Experience, ExperienceMemory
from flowiq_core.improvement import (
    apply_opportunity,
    diagnose_events,
    diagnose_flowiq,
    diagnose_oracle,
    diagnose_statistical,
    diagnose_structured,
)
from flowiq_core.scoring import evidence_quality, score_from_metrics
from flowiq_core.security import Org, SecurityGateway
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "v3"
CHARTS = ROOT / "charts" / "v3"
T_DIAG = 36.0
POLICY = policy_ortools


def _belief_changed(a: OperationalBelief, b: OperationalBelief) -> bool:
    if abs(a.unload_h - b.unload_h) > 1e-9:
        return True
    return (a.unload_night_h or None) != (b.unload_night_h or None)


def observe(sc: dict, belief: OperationalBelief) -> SandLogisticsSimV2:
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=SEED0 + sc["id"] * 17,
        policy=POLICY,
    )
    sim.run()
    return sim


def _metrics_dict(m, *, implement_cost: float, horizon_h: float, extra: dict | None = None) -> dict:
    out = {
        "cost_usd": m.cost_usd,
        "cost_with_pending_usd": m.cost_with_pending_usd + implement_cost,
        "cost_after_intervention_usd": m.cost_after_intervention_usd,
        "pending_penalty_usd": m.pending_penalty_usd,
        "cost_prospective_usd": m.cost_after_intervention_usd + m.pending_penalty_usd + implement_cost,
        "stages_done": m.stages_done,
        "stages_pending": m.stages_pending,
        "set_idle_h": m.set_idle_h,
        "set_interrupt_h": m.set_interrupt_h,
        "truck_wait_h": m.truck_wait_h,
        "mean_obs_unload_h": m.mean_obs_unload_h,
        "inadmissible": m.inadmissible,
        "mass_error_t": m.mass_balance_error_t,
        "deliveries": m.deliveries,
        "solver_calls": m.solver_calls,
        "solver_optimal": m.solver_optimal,
        "solver_feasible": m.solver_feasible,
        "solver_fallback": m.solver_fallback,
        "last_solver_status": m.last_solver_status,
        "horizon_h": horizon_h,
    }
    if extra:
        out.update(extra)
    return out


def replay(sc: dict, belief: OperationalBelief, implement_cost: float = 0.0) -> dict:
    """Replay histórico desde t=0 (conservado para protocol V3 / results/v3)."""
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=SEED0 + sc["id"] * 17,
        policy=POLICY,
    )
    m = sim.run()
    return _metrics_dict(
        m,
        implement_cost=implement_cost,
        horizon_h=sc["cfg"].horizon_h,
        extra={"replay_mode": "retrospective_from_t0"},
    )


def prospective_replay(
    sc: dict,
    belief0: OperationalBelief,
    belief_post: OperationalBelief,
    implement_cost: float = 0.0,
    t_change: float | None = None,
) -> dict:
    """Replay prospectivo: mismo mundo hasta t_change, luego belief_post."""
    t = float(sc.get("t_diag", T_DIAG) if t_change is None else t_change)
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief0,
        sc["true_world"],
        sc["disruptions"],
        seed=SEED0 + sc["id"] * 17,
        policy=POLICY,
        belief_change_at=(t, belief_post),
    )
    m = sim.run()
    return _metrics_dict(
        m,
        implement_cost=implement_cost,
        horizon_h=sc["cfg"].horizon_h,
        extra={"replay_mode": "prospective_belief_change_at", "t_change": t},
    )


def build_memory() -> ExperienceMemory:
    mem = ExperienceMemory()
    for i, (kind, unload, night, cost) in enumerate(
        [
            ("shift_effect", 0.5, 1.15, 900_000),
            ("congestion_effect", 0.9, None, 950_000),
            ("unload_mal_calibrado", 1.0, None, 980_000),
        ]
    ):
        decision = f"unload_h={unload}"
        if night is not None:
            decision = f"unload_h={unload};unload_night_h={night}"
        mem.add(
            Experience(
                id=f"good_{i}",
                org="orgA",
                problem_type="unload_calibration",
                context={
                    "kind": kind,
                    "duration_h": abs((night or unload) - 0.5),
                    "n_active_sets": 3,
                    "material": "sand",
                    "min_pad_storage_t": 0,
                },
                missing_info=[],
                decision=decision,
                policy="update_unload",
                expected={},
                observed={"cost_usd": cost, "inadmissible": 0},
                constraints={},
                evidence_level="simulated",
                model_version="v3",
            )
        )
    mem.add(
        Experience(
            id="bad_water",
            org="orgA",
            problem_type="unload_calibration",
            context={
                "kind": "shift_effect",
                "duration_h": 0.7,
                "n_active_sets": 3,
                "material": "water",
                "min_pad_storage_t": 0,
            },
            missing_info=[],
            decision="unload_h=2.5",
            policy="update_unload",
            expected={},
            observed={"cost_usd": 100.0, "inadmissible": 0},
            constraints={},
            evidence_level="simulated",
            model_version="v3",
            tags=["incompatible"],
        )
    )
    mem.add(
        Experience(
            id="obsolete",
            org="orgA",
            problem_type="unload_calibration",
            context={
                "kind": "shift_effect",
                "duration_h": 0.7,
                "n_active_sets": 3,
                "material": "sand",
                "min_pad_storage_t": 0,
            },
            missing_info=[],
            decision="unload_h=3.0",
            policy="update_unload",
            expected={},
            observed={"cost_usd": 50.0, "inadmissible": 1},
            constraints={},
            evidence_level="simulated",
            model_version="v3",
            tags=["obsolete"],
        )
    )
    return mem


def _parse_decision(decision: str) -> dict:
    out: dict = {}
    for part in decision.split(";"):
        part = part.strip()
        if part.startswith("unload_h="):
            out["unload_h"] = float(part.split("=", 1)[1])
        elif part.startswith("unload_night_h="):
            out["unload_night_h"] = float(part.split("=", 1)[1])
    return out


def run_method(name: str, sc: dict, belief0: OperationalBelief, memory: ExperienceMemory) -> dict:
    sim = observe(sc, belief0)
    obs = sim.observations_as_of(T_DIAG)

    if name == "A_original":
        opp = diagnose_statistical(obs, belief0)
        opp.proposed_change = {}
        opp.classification = "none"
        belief1 = belief0
        impl = 0.0
    elif name == "B_statistical":
        opp = diagnose_statistical(obs, belief0)
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "C_events":
        opp = diagnose_events(obs, belief0)
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "D_structured":
        opp = diagnose_structured(obs, belief0, memory)
        # D aplica experiencia sin filtro; parsear decisión extendida
        if opp.related_experiences:
            for e in memory.items:
                if e.id == opp.related_experiences[0]:
                    parsed = _parse_decision(e.decision)
                    if parsed:
                        opp.proposed_change = {**opp.proposed_change, **parsed, "from_experience": e.id}
                    break
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "E_flowiq":
        opp = diagnose_flowiq(obs, belief0, memory)
        if opp.related_experiences:
            for e in memory.items:
                if e.id == opp.related_experiences[0] and opp.proposed_change:
                    parsed = _parse_decision(e.decision)
                    # solo enriquecer si el filtro ya aceptó cambio
                    if parsed and "unload_h" in opp.proposed_change:
                        opp.proposed_change = {**opp.proposed_change, **parsed}
                    break
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "F_oracle":
        opp = diagnose_oracle(sc["true_world"].mechanism, belief0)
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    else:
        raise ValueError(name)

    rep = replay(sc, belief1, implement_cost=impl)
    changed = int(_belief_changed(belief0, belief1))
    family = sc["true_world"].label_family
    false_pos = int(changed == 1 and family == "adequate")
    if family == "wrong_assumption":
        detect_ok = int(changed == 1)
    elif family == "adequate":
        detect_ok = int(changed == 0)
    else:
        detect_ok = int(changed == 0)

    score = score_from_metrics(rep, ref_cost=rep["cost_with_pending_usd"])
    eq = evidence_quality(len(obs.unload_events), 4, 6)

    return {
        "scenario": sc["id"],
        "split": sc["split"],
        "family": family,
        "mechanism": sc["true_world"].mechanism,
        "method": name,
        "classification": opp.classification,
        "proposed_unload": belief1.unload_h,
        "proposed_unload_night": belief1.unload_night_h if belief1.unload_night_h is not None else "",
        "changed": changed,
        "false_positive": false_pos,
        "detect_ok": detect_ok,
        "cost_with_pending_usd": rep["cost_with_pending_usd"],
        "stages_done": rep["stages_done"],
        "stages_pending": rep["stages_pending"],
        "set_idle_h": rep["set_idle_h"],
        "inadmissible": rep["inadmissible"],
        "mass_error_t": rep["mass_error_t"],
        "n_obs_unload": len(obs.unload_events),
        "solver_calls": rep["solver_calls"],
        "solver_optimal": rep["solver_optimal"],
        "solver_fallback": rep["solver_fallback"],
        "last_solver_status": rep["last_solver_status"],
        "score": score.get("score"),
        "evidence_quality": eq["score"],
        "reasons": "|".join(opp.reasons[:12]),
    }


def pick_reference(dev_rows: list[dict]) -> str:
    med = {}
    for name in ("B_statistical", "C_events"):
        vals = [r["cost_with_pending_usd"] for r in dev_rows if r["method"] == name]
        med[name] = float(np.median(vals))
    if abs(med["B_statistical"] - med["C_events"]) / max(med["C_events"], 1) <= 0.01:
        return "C_events"
    return "B_statistical" if med["B_statistical"] < med["C_events"] else "C_events"


def summarize(rows: list[dict], ref: str, split: str) -> list[dict]:
    sub = [r for r in rows if r["split"] == split]
    methods = sorted({r["method"] for r in sub})
    out = []
    rng = np.random.default_rng(SEED0)
    for m in methods:
        paired = []
        for sid in sorted({r["scenario"] for r in sub}):
            a = next(r for r in sub if r["scenario"] == sid and r["method"] == m)
            b = next(r for r in sub if r["scenario"] == sid and r["method"] == ref)
            paired.append(a["cost_with_pending_usd"] - b["cost_with_pending_usd"])
        arr = np.array(paired)
        boot = rng.choice(arr, size=(4000, len(arr)), replace=True).mean(axis=1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        ref_med = float(np.median([r["cost_with_pending_usd"] for r in sub if r["method"] == ref]))
        out.append(
            {
                "split": split,
                "method": m,
                "ref": ref,
                "n": len(arr),
                "median_cost": float(np.median([r["cost_with_pending_usd"] for r in sub if r["method"] == m])),
                "mean_delta_vs_ref": float(arr.mean()),
                "median_delta_vs_ref": float(np.median(arr)),
                "pct_vs_ref_median": float(np.median(arr) / max(ref_med, 1.0)),
                "boot_mean_lo": float(lo),
                "boot_mean_hi": float(hi),
                "false_positive_rate": float(np.mean([r["false_positive"] for r in sub if r["method"] == m])),
                "detect_ok_rate": float(np.mean([r["detect_ok"] for r in sub if r["method"] == m])),
                "inadmissible_total": int(sum(r["inadmissible"] for r in sub if r["method"] == m)),
                "mean_solver_calls": float(np.mean([r["solver_calls"] for r in sub if r["method"] == m])),
                "mean_solver_optimal": float(np.mean([r["solver_optimal"] for r in sub if r["method"] == m])),
            }
        )
    return out


def memory_curve(eval_ids: list[int], belief0: OperationalBelief) -> list[dict]:
    rows = []
    base_mem = build_memory()
    for n in (0, 10, 25, 50, 100):
        mem = ExperienceMemory()
        mem.items = list(base_mem.items[: min(n, len(base_mem.items))])
        while len(mem.items) < n:
            k = len(mem.items)
            mem.add(
                Experience(
                    id=f"pad_{k}",
                    org="orgA",
                    problem_type="unload_calibration",
                    context={
                        "kind": "unload_mal_calibrado",
                        "duration_h": 0.4,
                        "n_active_sets": 3,
                        "material": "sand",
                        "min_pad_storage_t": 0,
                    },
                    missing_info=[],
                    decision="unload_h=0.95",
                    policy="update_unload",
                    expected={},
                    observed={"cost_usd": 1e6, "inadmissible": 0},
                    constraints={},
                    evidence_level="simulated",
                    model_version="v3",
                )
            )
        for i in eval_ids:
            sc = scenario(i)
            rows.append({**run_method("E_flowiq", sc, belief0, mem), "memory_n": n})
            rows.append({**run_method("D_structured", sc, belief0, mem), "memory_n": n})
    return rows


def collaboration() -> list[dict]:
    gw = SecurityGateway()
    gw.register(Org("A", "A"))
    gw.register(Org("B", "B"))
    good = Experience(
        id="share_unload",
        org="A",
        problem_type="unload_calibration",
        context={
            "kind": "shift_effect",
            "duration_h": 0.7,
            "n_active_sets": 3,
            "material": "sand",
            "min_pad_storage_t": 0,
        },
        missing_info=[],
        decision="unload_h=0.5;unload_night_h=1.15",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 900000, "set_idle_h": 1, "shortfalls": 0, "inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="v3",
    )
    bad = Experience(
        id="share_price",
        org="A",
        problem_type="unload_calibration",
        context={
            "kind": "shift_effect",
            "duration_h": 0.7,
            "material": "sand",
            "price": 99,
            "min_pad_storage_t": 0,
            "n_active_sets": 3,
        },
        missing_info=[],
        decision="unload_h=1.15",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 1},
        constraints={},
        evidence_level="simulated",
        model_version="v3",
    )
    assert gw.share("A", good) is not None
    assert gw.share("A", bad) is None
    denied = False
    try:
        gw.get_private("A", "B")
    except PermissionError:
        denied = True
    Path(OUT).mkdir(parents=True, exist_ok=True)
    Path(OUT / "security_audit_v3.json").write_text(json.dumps(gw.audit, indent=2))
    return [
        {
            "condition": "export_ok_price_blocked",
            "private_denied": int(denied),
            "export_ok": 1,
            "price_blocked": 1,
        }
    ]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def plots(summary_eval: list[dict], mem_rows: list[dict]) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    labels = [s["method"] for s in summary_eval]
    vals = [s["median_cost"] for s in summary_eval]
    ax.bar(range(len(labels)), vals, color="#1B4F72")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=8)
    ax.set_ylabel("Costo mediano con pendiente (USD hip.)")
    ax.set_title("Evaluación V3 — mismo OR-Tools, distinto belief")
    fig.tight_layout()
    fig.savefig(CHARTS / "economic_impact_v3.png", dpi=140)
    plt.close(fig)

    xs, ye, yd = [], [], []
    for n in (0, 10, 25, 50, 100):
        e = [r["cost_with_pending_usd"] for r in mem_rows if r["method"] == "E_flowiq" and r["memory_n"] == n]
        d = [r["cost_with_pending_usd"] for r in mem_rows if r["method"] == "D_structured" and r["memory_n"] == n]
        if e:
            xs.append(n)
            ye.append(float(np.median(e)))
            yd.append(float(np.median(d)))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(xs, ye, "o-", label="E FlowIQ (filtro)", color="#2F6F4E")
    ax.plot(xs, yd, "s--", label="D memoria sin filtro", color="#7A736A")
    ax.set_xlabel("Experiencias en memoria (tamaño efectivo)")
    ax.set_ylabel("Costo mediano (USD hip.)")
    ax.legend(frameon=False)
    ax.set_title("Curva de memoria V3 — ablación filtro")
    fig.tight_layout()
    fig.savefig(CHARTS / "learning_curve_v3.png", dpi=140)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    memory.save(OUT / "experiences_train_v3.json")
    methods = ["A_original", "B_statistical", "C_events", "D_structured", "E_flowiq", "F_oracle"]
    rows = []
    for i in range(24):
        sc = scenario(i)
        for m in methods:
            rows.append(run_method(m, sc, belief0, memory))
        print(
            "scenario",
            i,
            sc["true_world"].label_family,
            sc["true_world"].mechanism,
            "solver",
            rows[-1]["solver_calls"],
            flush=True,
        )
    write_csv(OUT / "eval_all.csv", rows)

    ref = pick_reference([r for r in rows if r["split"] == "dev"])
    summary_dev = summarize(rows, ref, "dev")
    summary_eval = summarize(rows, ref, "eval")
    write_csv(OUT / "summary_dev.csv", summary_dev)
    write_csv(OUT / "summary_eval.csv", summary_eval)

    mem_rows = memory_curve([i for i in range(24) if i % 2 == 1], belief0)
    write_csv(OUT / "memory_curve.csv", mem_rows)
    collab = collaboration()
    write_csv(OUT / "collaboration_v3.csv", collab)
    plots(summary_eval, mem_rows)

    e = next(s for s in summary_eval if s["method"] == "E_flowiq")
    d = next(s for s in summary_eval if s["method"] == "D_structured")
    total_solver = int(sum(r["solver_calls"] for r in rows))
    verdict = {
        "protocol": "EXPERIMENT_PROTOCOL_V3",
        "optimizer": "OR-Tools CP-SAT via policy_ortools",
        "total_solver_calls": total_solver,
        "reference_selected_on_dev": ref,
        "E_pct_vs_ref_eval": e["pct_vs_ref_median"],
        "E_boot_mean": [e["boot_mean_lo"], e["boot_mean_hi"]],
        "E_false_positive_rate_eval": e["false_positive_rate"],
        "E_detect_ok_rate_eval": e["detect_ok_rate"],
        "D_false_positive_rate_eval": d["false_positive_rate"],
        "criteria_economic_5pct": bool(e["pct_vs_ref_median"] <= -0.05 and e["boot_mean_hi"] < 0),
        "criteria_fp_controlled": bool(e["false_positive_rate"] <= 0.0),
        "human_productivity_30pct": "N/A — sin sujetos",
        "collaboration": collab,
    }
    Path(OUT / "verdict_v3.json").write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict, indent=2), flush=True)
    for s in summary_eval:
        print(
            s["method"],
            "med",
            round(s["median_cost"]),
            "d%",
            round(100 * s["pct_vs_ref_median"], 2),
            "fp",
            round(s["false_positive_rate"], 2),
            "ok",
            round(s["detect_ok_rate"], 2),
            "solv",
            round(s["mean_solver_calls"], 1),
            flush=True,
        )


if __name__ == "__main__":
    main()
