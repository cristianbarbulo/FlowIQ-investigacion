"""Laboratorio L17 — genera experiencias, compara métodos, curva de memoria, colaboración.

Criterios congelados en EXPERIMENT_PROTOCOL.md. No inventa resultados.
"""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from baselines.policies import policy_none, policy_rolling, policy_rules
from flowiq_core.decide import POLICY_MAP, choose_policy
from flowiq_core.experience import Experience, ExperienceMemory
from flowiq_core.security import Org, SecurityGateway
from simulation.model import Config, Disruption, SandLogisticsSim, default_plan

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
CHARTS = ROOT / "charts"
SEED0 = 20261206
N_TRAIN = 70
N_EVAL = 30
MEMORY_SIZES = [0, 10, 25, 50]


def make_scenario(i: int) -> dict:
    rng = np.random.default_rng(SEED0 + i)
    cfg = Config()
    # variación controlada
    cfg.n_trucks = int(rng.choice([6, 8, 10]))
    cfg.pad_stock0_t = float(rng.uniform(150, 320))
    cfg.depot_stock0_t = [float(rng.uniform(2000, 4000)), float(rng.uniform(2000, 4000))]
    kind = str(rng.choice(["pause", "delay", "pause"]))
    duration = float(rng.choice([2.0, 4.0, 6.0, 10.0, 14.0]))
    set_id = int(rng.integers(0, cfg.n_sets))
    start = float(rng.uniform(4.0, 20.0))
    disruption = Disruption(set_id=set_id, start_h=start, duration_h=duration, kind=kind)
    # algunos escenarios sin oportunidad: plan ya adecuado (sin disrupción fuerte)
    if i % 11 == 0:
        disruption = Disruption(set_id=set_id, start_h=start, duration_h=1.0, kind="pause")
    return {"i": i, "cfg": cfg, "disruption": disruption, "plan": default_plan(cfg)}


def run_once(cfg, plan, disruption, policy_fn, reschedule_flag=False) -> dict:
    sim = SandLogisticsSim(cfg, plan, [disruption], policy=policy_fn)
    if reschedule_flag:
        sim.metrics.reschedules += 1
    m = sim.run()
    return {
        "set_idle_h": m.set_idle_h,
        "truck_wait_h": m.truck_wait_h,
        "truck_km": m.truck_km,
        "deliveries": m.deliveries,
        "shortfalls": m.shortfalls,
        "cost_usd": m.cost_usd,
        "inadmissible": m.inadmissible,
        "mass_balance_error_t": m.mass_balance_error_t,
        "sand_consumed_t": m.sand_consumed_t,
        "sand_delivered_t": m.sand_delivered_t,
    }


def current_context(sc: dict) -> dict:
    d = sc["disruption"]
    cfg = sc["cfg"]
    return {
        "kind": d.kind,
        "duration_h": d.duration_h,
        "n_active_sets": cfg.n_sets,
        "material": "sand",
        "depot_stock_total": int(sum(cfg.depot_stock0_t)),
        "min_stock_required": int(cfg.sand_per_stage_t),
        "pad_storage_t": cfg.pad_storage_t,
        "min_pad_storage_t": 200.0,
    }


def build_memory(train_ids: list[int]) -> ExperienceMemory:
    mem = ExperienceMemory()
    policies = [("none", policy_none), ("rules", policy_rules), ("rolling", policy_rolling)]
    for i in train_ids:
        sc = make_scenario(i)
        for name, fn in policies:
            obs = run_once(sc["cfg"], sc["plan"], sc["disruption"], fn, reschedule_flag=(name != "none"))
            exp = Experience(
                id=f"t{i}_{name}",
                org="orgA",
                problem_type="sand_disruption",
                context={
                    **current_context(sc),
                    "scenario_i": i,
                },
                missing_info=[],
                decision=name,
                policy=name,
                expected={"cost_usd": obs["cost_usd"]},
                observed=obs,
                constraints={"material": "sand"},
                evidence_level="simulated",
                model_version="sim-0.1",
                tags=[],
            )
            # marcar peores experiencias de none en disrupciones largas como referencia negativa
            if name == "none" and sc["disruption"].duration_h >= 10:
                exp.tags.append("negative_example")
            mem.add(exp)
        # experiencia incompatible deliberada: dice rolling pero contexto de material agua
        bad = Experience(
            id=f"t{i}_bad",
            org="orgA",
            problem_type="sand_disruption",
            context={**current_context(sc), "material": "water"},
            missing_info=[],
            decision="rolling",
            policy="rolling",
            expected={},
            observed={"cost_usd": 0.0, "inadmissible": 0},
            constraints={},
            evidence_level="simulated",
            model_version="sim-0.1",
            tags=["incompatible"],
        )
        mem.add(bad)
    return mem


def evaluate(methods: dict, eval_ids: list[int], memory: ExperienceMemory, memory_cap: int | None) -> list[dict]:
    mem = ExperienceMemory()
    items = memory.items
    if memory_cap is not None:
        # solo experiencias de aprendizaje, sin las incompatibles forzadas al tope
        usable = [e for e in items if "incompatible" not in e.tags]
        # mantener también algunas incompatibles para probar descarte
        bad = [e for e in items if "incompatible" in e.tags][: max(1, memory_cap // 10)]
        mem.items = usable[:memory_cap] + bad
    else:
        mem.items = list(items)

    rows = []
    for i in eval_ids:
        sc = make_scenario(i)
        ctx = current_context(sc)
        for method, mode in methods.items():
            t0 = time.perf_counter()
            queries = 0
            if mode in ("structured", "flowiq"):
                pol_name, reasons = choose_policy(mem, ctx, mode=mode)
                queries = 1 + len(reasons)
            else:
                pol_name, reasons = mode, []
            fn = POLICY_MAP[pol_name]
            obs = run_once(sc["cfg"], sc["plan"], sc["disruption"], fn, reschedule_flag=(pol_name != "none"))
            elapsed = time.perf_counter() - t0
            rejected = sum(1 for r in reasons if r.startswith("reject:"))
            accepted = sum(1 for r in reasons if r.startswith("accept:") or r.startswith("selected:"))
            rows.append(
                {
                    "scenario": i,
                    "method": method,
                    "policy": pol_name,
                    "memory_n": len(mem.items),
                    "cost_usd": obs["cost_usd"],
                    "set_idle_h": obs["set_idle_h"],
                    "inadmissible": obs["inadmissible"],
                    "mass_error_t": obs["mass_balance_error_t"],
                    "queries": queries,
                    "seconds": elapsed,
                    "rejected_inapplicable": rejected,
                    "accepted_experiences": accepted,
                    "kind": sc["disruption"].kind,
                    "duration_h": sc["disruption"].duration_h,
                }
            )
    return rows


def collaboration_test() -> list[dict]:
    gw = SecurityGateway()
    gw.register(Org("A", "OrgA"))
    gw.register(Org("B", "OrgB"))
    # experiencia útil de A
    good = Experience(
        id="share1",
        org="A",
        problem_type="sand_disruption",
        context={"kind": "pause", "duration_h": 6.0, "n_active_sets": 3, "material": "sand", "min_pad_storage_t": 200},
        missing_info=[],
        decision="rolling",
        policy="rolling",
        expected={},
        observed={"cost_usd": 1000.0, "set_idle_h": 0.5, "shortfalls": 0, "inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="sim-0.1",
    )
    # intento con precio prohibido
    bad = Experience(
        id="share_bad",
        org="A",
        problem_type="sand_disruption",
        context={"kind": "pause", "duration_h": 6.0, "material": "sand", "price": 99},
        missing_info=[],
        decision="rolling",
        policy="rolling",
        expected={},
        observed={"cost_usd": 1.0},
        constraints={},
        evidence_level="simulated",
        model_version="sim-0.1",
    )
    gw.put_private("A", good)
    gw.put_private("A", bad)
    shared_ok = gw.share("A", good) is not None
    shared_block = gw.share("A", bad) is None
    denied = False
    try:
        gw.get_private("A", "B")
    except PermissionError:
        denied = True
    # B con/sin experiencia externa
    rows = []
    for label, use_shared in [("B_sin_externa", False), ("B_con_externa", True)]:
        mem = ExperienceMemory()
        if use_shared and shared_ok:
            mem.add(
                Experience(
                    id="ext",
                    org="shared",
                    problem_type="sand_disruption",
                    context={"kind": "pause", "duration_h": 6.0, "n_active_sets": 3, "material": "sand", "min_pad_storage_t": 200},
                    missing_info=[],
                    decision="rolling",
                    policy="rolling",
                    expected={},
                    observed={"cost_usd": 1000.0, "inadmissible": 0},
                    constraints={},
                    evidence_level="simulated",
                    model_version="sim-0.1",
                )
            )
        # evaluar 10 escenarios de B
        costs = []
        for i in range(200, 210):
            sc = make_scenario(i)
            ctx = current_context(sc)
            pol, _ = choose_policy(mem, ctx, mode="flowiq" if use_shared else "rolling")
            obs = run_once(sc["cfg"], sc["plan"], sc["disruption"], POLICY_MAP[pol], True)
            costs.append(obs["cost_usd"])
        rows.append(
            {
                "condition": label,
                "mean_cost": float(np.mean(costs)),
                "share_allowed": int(shared_ok),
                "share_blocked_sensitive": int(shared_block),
                "private_access_denied": int(denied),
            }
        )
    Path(OUT / "security_audit.json").write_text(json.dumps(gw.audit, indent=2))
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("")
        return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def paired_summary(rows: list[dict], ref: str = "C_rolling") -> list[dict]:
    by = {}
    for r in rows:
        by.setdefault((r["scenario"], r["method"]), r)
    methods = sorted({r["method"] for r in rows})
    out = []
    rng = np.random.default_rng(SEED0)
    for m in methods:
        diffs = []
        effort = []
        inad = 0
        for sc in sorted({r["scenario"] for r in rows}):
            a = by[(sc, m)]
            b = by[(sc, ref)]
            diffs.append(a["cost_usd"] - b["cost_usd"])
            effort.append(a["queries"] - b["queries"])
            inad += int(a["inadmissible"])
        diffs = np.array(diffs)
        boot = rng.choice(diffs, size=(4000, len(diffs)), replace=True).mean(axis=1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        out.append(
            {
                "method": m,
                "ref": ref,
                "n": len(diffs),
                "median_cost": float(np.median([by[(sc, m)]["cost_usd"] for sc in sorted({r['scenario'] for r in rows})])),
                "median_delta_cost_vs_ref": float(np.median(diffs)),
                "mean_delta_cost_vs_ref": float(np.mean(diffs)),
                "boot95_lo": float(lo),
                "boot95_hi": float(hi),
                "pct_cost_vs_ref_median": float(
                    np.median(diffs)
                    / max(1.0, np.median([by[(sc, ref)]["cost_usd"] for sc in sorted({r['scenario'] for r in rows})]))
                ),
                "mean_delta_queries": float(np.mean(effort)),
                "inadmissible_total": inad,
            }
        )
    return out


def plot_learning(rows: list[dict]) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    # solo FlowIQ por tamaño de memoria
    xs, ys = [], []
    for n in MEMORY_SIZES:
        chunk = [r["cost_usd"] for r in rows if r["method"] == f"E_flowiq_m{n}"]
        if chunk:
            xs.append(n)
            ys.append(float(np.median(chunk)))
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(xs, ys, marker="o", color="#1B4F72", lw=1.6)
    ax.set_xlabel("Experiencias en memoria")
    ax.set_ylabel("Costo mediano (USD hipotéticos)")
    ax.set_title("Curva de aprendizaje — conjunto de evaluación")
    fig.tight_layout()
    fig.savefig(CHARTS / "learning_curve.png", dpi=140)
    plt.close(fig)


def plot_methods(summary: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.4))
    labels = [s["method"] for s in summary]
    vals = [s["median_cost"] for s in summary]
    ax.bar(range(len(labels)), vals, color="#2F6F4E")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("Costo mediano (USD hipotéticos)")
    ax.set_title("Métodos — evaluación")
    fig.tight_layout()
    fig.savefig(CHARTS / "cost_by_method.png", dpi=140)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    train_ids = list(range(N_TRAIN))
    eval_ids = list(range(N_TRAIN, N_TRAIN + N_EVAL))
    print("generando memoria…", flush=True)
    memory = build_memory(train_ids)
    memory.save(OUT / "experiences_train.json")
    print("experiencias", len(memory.items), flush=True)

    base_methods = {
        "A_none": "none",
        "B_rules": "rules",
        "C_rolling": "rolling",
        "D_structured": "structured",
        "E_flowiq": "flowiq",
    }
    print("evaluación base…", flush=True)
    base_rows = evaluate(base_methods, eval_ids, memory, memory_cap=50)
    write_csv(OUT / "eval_base.csv", base_rows)
    summary = paired_summary(base_rows)
    write_csv(OUT / "summary_base.csv", summary)

    print("curva de memoria…", flush=True)
    learn_rows = []
    for n in MEMORY_SIZES:
        rows = evaluate({"E_flowiq_m%s" % n: "flowiq"}, eval_ids, memory, memory_cap=n)
        # también C como ancla
        rows += evaluate({"C_rolling_m%s" % n: "rolling"}, eval_ids, memory, memory_cap=n)
        learn_rows.extend(rows)
    write_csv(OUT / "eval_memory.csv", learn_rows)
    plot_learning(learn_rows)
    plot_methods(summary)

    print("colaboración…", flush=True)
    collab = collaboration_test()
    write_csv(OUT / "collaboration.csv", collab)

    # veredicto preliminar
    e = next(s for s in summary if s["method"] == "E_flowiq")
    c = next(s for s in summary if s["method"] == "C_rolling")
    d = next(s for s in summary if s["method"] == "D_structured")
    verdict = {
        "ref_C_median_cost": c["median_cost"],
        "E_median_cost": e["median_cost"],
        "E_pct_vs_C": e["pct_cost_vs_ref_median"],
        "E_boot95": [e["boot95_lo"], e["boot95_hi"]],
        "D_pct_vs_C": d["pct_cost_vs_ref_median"],
        "E_inadmissible": e["inadmissible_total"],
        "criteria_cost_5pct": bool(e["pct_cost_vs_ref_median"] <= -0.05 and e["boot95_hi"] < 0),
        "collaboration": collab,
    }
    Path(OUT / "verdict_partial.json").write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict, indent=2), flush=True)
    for s in summary:
        print(
            s["method"],
            "med_cost",
            round(s["median_cost"]),
            "delta%",
            round(100 * s["pct_cost_vs_ref_median"], 2),
            "boot",
            round(s["boot95_lo"]),
            round(s["boot95_hi"]),
            flush=True,
        )


if __name__ == "__main__":
    main()
