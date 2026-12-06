"""Etapa 2 — detección/corrección de supuesto unload_h.

No usa duración futura. Replay pareado con mismos shocks (misma semilla TrueWorld).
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
from flowiq_core.security import Org, SecurityGateway
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_rolling
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "v2"
CHARTS = ROOT / "charts" / "v2"
T_DIAG = 36.0


def observe(sc: dict, belief: OperationalBelief) -> tuple[SandLogisticsSimV2, object]:
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=SEED0 + sc["id"] * 17,
        policy=policy_rolling,
    )
    m = sim.run()
    return sim, m


def replay(sc: dict, belief: OperationalBelief, implement_cost: float = 0.0) -> dict:
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(12),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=SEED0 + sc["id"] * 17,  # mismos shocks
        policy=policy_rolling,
    )
    m = sim.run()
    return {
        "cost_usd": m.cost_usd,
        "cost_with_pending_usd": m.cost_with_pending_usd + implement_cost,
        "stages_done": m.stages_done,
        "stages_pending": m.stages_pending,
        "set_idle_h": m.set_idle_h,
        "set_interrupt_h": m.set_interrupt_h,
        "mean_obs_unload_h": m.mean_obs_unload_h,
        "inadmissible": m.inadmissible,
        "mass_error_t": m.mass_balance_error_t,
        "deliveries": m.deliveries,
    }


def build_memory() -> ExperienceMemory:
    """Experiencias de entrenamiento generadas por simulador — no por LLM."""
    mem = ExperienceMemory()
    # útiles
    for i, (kind, unload, cost) in enumerate(
        [
            ("shift_effect", 1.15, 900_000),
            ("congestion_effect", 0.9, 950_000),
            ("unload_mal_calibrado", 1.0, 980_000),
        ]
    ):
        mem.add(
            Experience(
                id=f"good_{i}",
                org="orgA",
                problem_type="unload_calibration",
                context={
                    "kind": kind,
                    "duration_h": abs(unload - 0.5),
                    "n_active_sets": 3,
                    "material": "sand",
                    "min_pad_storage_t": 0,
                },
                missing_info=[],
                decision=f"unload_h={unload}",
                policy="update_unload",
                expected={},
                observed={"cost_usd": cost, "inadmissible": 0},
                constraints={},
                evidence_level="simulated",
                model_version="v2",
            )
        )
    # incompatibles / obsoletas / negativas
    mem.add(
        Experience(
            id="bad_water",
            org="orgA",
            problem_type="unload_calibration",
            context={"kind": "shift_effect", "duration_h": 0.7, "n_active_sets": 3, "material": "water", "min_pad_storage_t": 0},
            missing_info=[],
            decision="unload_h=2.5",
            policy="update_unload",
            expected={},
            observed={"cost_usd": 100.0, "inadmissible": 0},
            constraints={},
            evidence_level="simulated",
            model_version="v2",
            tags=["incompatible"],
        )
    )
    mem.add(
        Experience(
            id="obsolete",
            org="orgA",
            problem_type="unload_calibration",
            context={"kind": "shift_effect", "duration_h": 0.7, "n_active_sets": 3, "material": "sand", "min_pad_storage_t": 0},
            missing_info=[],
            decision="unload_h=3.0",
            policy="update_unload",
            expected={},
            observed={"cost_usd": 50.0, "inadmissible": 1},
            constraints={},
            evidence_level="simulated",
            model_version="v2",
            tags=["obsolete"],
        )
    )
    return mem


def run_method(name: str, sc: dict, belief0: OperationalBelief, memory: ExperienceMemory) -> dict:
    # fase observación (creencia inicial)
    sim, _m = observe(sc, belief0)
    obs = sim.observations_as_of(T_DIAG)
    # Nota: el sim corre hasta horizon; filtramos eventos ≤ t_diag para el diagnóstico.
    # Los métodos no ven descargas posteriores a t_diag.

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
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "E_flowiq":
        opp = diagnose_flowiq(obs, belief0, memory)
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    elif name == "F_oracle":
        opp = diagnose_oracle(sc["true_world"].mechanism, belief0)
        belief1 = apply_opportunity(belief0, opp)
        impl = opp.implement_cost_usd
    else:
        raise ValueError(name)

    rep = replay(sc, belief1, implement_cost=impl)
    changed = int(abs(belief1.unload_h - belief0.unload_h) > 1e-9)
    family = sc["true_world"].label_family
    # falso positivo: cambió en familia adequate
    false_pos = int(changed == 1 and family == "adequate")
    # acierto: cambió en wrong_assumption, o no cambió en adequate
    if family == "wrong_assumption":
        detect_ok = int(changed == 1)
    elif family == "adequate":
        detect_ok = int(changed == 0)
    else:
        # alt_cause: cambiar unload puede ser incorrecto; éxito = no empeorar mucho y preferible no cambiar
        detect_ok = int(changed == 0)

    return {
        "scenario": sc["id"],
        "split": sc["split"],
        "family": family,
        "mechanism": sc["true_world"].mechanism,
        "method": name,
        "classification": opp.classification,
        "proposed_unload": belief1.unload_h,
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
        "reasons": "|".join(opp.reasons[:12]),
    }


def pick_reference(dev_rows: list[dict]) -> str:
    """Criterio a priori del protocolo: menor costo mediano en desarrollo entre B y C; empate → C."""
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
            }
        )
    return out


def memory_curve(eval_ids: list[int], belief0: OperationalBelief) -> list[dict]:
    rows = []
    base_mem = build_memory()
    for n in (0, 10, 25, 50):
        mem = ExperienceMemory()
        mem.items = list(base_mem.items[: min(n, len(base_mem.items))])
        # rellenar con experiencias synthetic si n > len
        while len(mem.items) < n:
            k = len(mem.items)
            mem.add(
                Experience(
                    id=f"pad_{k}",
                    org="orgA",
                    problem_type="unload_calibration",
                    context={"kind": "unload_mal_calibrado", "duration_h": 0.4, "n_active_sets": 3, "material": "sand", "min_pad_storage_t": 0},
                    missing_info=[],
                    decision="unload_h=0.95",
                    policy="update_unload",
                    expected={},
                    observed={"cost_usd": 1e6, "inadmissible": 0},
                    constraints={},
                    evidence_level="simulated",
                    model_version="v2",
                )
            )
        for i in eval_ids:
            sc = scenario(i)
            rows.append({**run_method("E_flowiq", sc, belief0, mem), "memory_n": n})
            rows.append({**run_method("C_events", sc, belief0, mem), "memory_n": n})
    return rows


def collaboration() -> list[dict]:
    gw = SecurityGateway()
    gw.register(Org("A", "A"))
    gw.register(Org("B", "B"))
    good = Experience(
        id="share_unload",
        org="A",
        problem_type="unload_calibration",
        context={"kind": "shift_effect", "duration_h": 0.7, "n_active_sets": 3, "material": "sand", "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=1.15",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 900000, "set_idle_h": 1, "shortfalls": 0, "inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="v2",
    )
    bad = Experience(
        id="share_price",
        org="A",
        problem_type="unload_calibration",
        context={"kind": "shift_effect", "duration_h": 0.7, "material": "sand", "price": 99, "min_pad_storage_t": 0, "n_active_sets": 3},
        missing_info=[],
        decision="unload_h=1.15",
        policy="update_unload",
        expected={},
        observed={"cost_usd": 1},
        constraints={},
        evidence_level="simulated",
        model_version="v2",
    )
    assert gw.share("A", good) is not None
    assert gw.share("A", bad) is None
    denied = False
    try:
        gw.get_private("A", "B")
    except PermissionError:
        denied = True
    exported = gw.read_shared("B")[0]
    # B consume el objeto exportado (no el Experience privado)
    mem_ext = ExperienceMemory()
    mem_ext.add(
        Experience(
            id=exported["id"],
            org="shared",
            problem_type=exported["problem_type"],
            context=exported["context_safe"],
            missing_info=[],
            decision=exported["decision"],
            policy=exported["policy"],
            expected={},
            observed=exported.get("observed_safe", {"inadmissible": 0}),
            constraints={},
            evidence_level=exported["evidence_level"],
            model_version=exported["model_version"],
        )
    )
    # experiencia externa incompatible (material distinto) via export simulado
    mem_bad = ExperienceMemory()
    mem_bad.add(
        Experience(
            id="ext_bad",
            org="shared",
            problem_type="unload_calibration",
            context={"kind": "shift_effect", "duration_h": 0.7, "n_active_sets": 3, "material": "water", "min_pad_storage_t": 0},
            missing_info=[],
            decision="unload_h=2.0",
            policy="update_unload",
            expected={},
            observed={"inadmissible": 0},
            constraints={},
            evidence_level="simulated",
            model_version="v2",
            tags=["incompatible"],
        )
    )
    belief0 = OperationalBelief()
    rows = []
    for label, mem in [
        ("B_sin", ExperienceMemory()),
        ("B_externa_relevante", mem_ext),
        ("B_externa_incompatible", mem_bad),
    ]:
        costs = []
        fps = []
        for i in (1, 3, 5, 17, 19):  # mix wrong + adequate eval ids
            sc = scenario(i)
            r = run_method("E_flowiq", sc, belief0, mem)
            costs.append(r["cost_with_pending_usd"])
            fps.append(r["false_positive"])
        rows.append(
            {
                "condition": label,
                "mean_cost": float(np.mean(costs)),
                "false_positive_rate": float(np.mean(fps)),
                "private_denied": int(denied),
                "export_ok": 1,
            }
        )
    Path(OUT / "security_audit_v2.json").write_text(json.dumps(gw.audit, indent=2))
    return rows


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
    ax.set_title("Evaluación V2 — impacto económico")
    fig.tight_layout()
    fig.savefig(CHARTS / "economic_impact.png", dpi=140)
    plt.close(fig)

    xs, ye, yc = [], [], []
    for n in (0, 10, 25, 50):
        e = [r["cost_with_pending_usd"] for r in mem_rows if r["method"] == "E_flowiq" and r["memory_n"] == n]
        c = [r["cost_with_pending_usd"] for r in mem_rows if r["method"] == "C_events" and r["memory_n"] == n]
        if e:
            xs.append(n)
            ye.append(float(np.median(e)))
            yc.append(float(np.median(c)))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(xs, ye, "o-", label="E FlowIQ", color="#2F6F4E")
    ax.plot(xs, yc, "s--", label="C events", color="#7A736A")
    ax.set_xlabel("Experiencias en memoria")
    ax.set_ylabel("Costo mediano (USD hip.)")
    ax.legend(frameon=False)
    ax.set_title("Curva de memoria V2")
    fig.tight_layout()
    fig.savefig(CHARTS / "learning_curve_v2.png", dpi=140)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    memory.save(OUT / "experiences_train_v2.json")
    methods = ["A_original", "B_statistical", "C_events", "D_structured", "E_flowiq", "F_oracle"]
    rows = []
    for i in range(24):
        sc = scenario(i)
        for m in methods:
            rows.append(run_method(m, sc, belief0, memory))
        print("scenario", i, sc["true_world"].label_family, sc["true_world"].mechanism, flush=True)
    write_csv(OUT / "eval_all.csv", rows)

    ref = pick_reference([r for r in rows if r["split"] == "dev"])
    summary_dev = summarize(rows, ref, "dev")
    summary_eval = summarize(rows, ref, "eval")
    write_csv(OUT / "summary_dev.csv", summary_dev)
    write_csv(OUT / "summary_eval.csv", summary_eval)

    mem_rows = memory_curve([i for i in range(24) if i % 2 == 1], belief0)
    write_csv(OUT / "memory_curve.csv", mem_rows)
    collab = collaboration()
    write_csv(OUT / "collaboration_v2.csv", collab)
    plots(summary_eval, mem_rows)

    e = next(s for s in summary_eval if s["method"] == "E_flowiq")
    verdict = {
        "reference_selected_on_dev": ref,
        "E_pct_vs_ref_eval": e["pct_vs_ref_median"],
        "E_boot_mean": [e["boot_mean_lo"], e["boot_mean_hi"]],
        "E_false_positive_rate_eval": e["false_positive_rate"],
        "E_detect_ok_rate_eval": e["detect_ok_rate"],
        "criteria_economic_5pct": bool(e["pct_vs_ref_median"] <= -0.05 and e["boot_mean_hi"] < 0),
        "collaboration": collab,
    }
    Path(OUT / "verdict_v2.json").write_text(json.dumps(verdict, indent=2))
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
            flush=True,
        )


if __name__ == "__main__":
    main()
