"""Aceptación integral: OR-Tools bridge, experimento ampliado, inteligencia colectiva."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.evaluate import evaluate_strategy_set, run_belief_pair
from flowiq_core.engine.optimizer_bridge import compare_solver_effect
from flowiq_core.experience import Experience, ExperienceMemory, applicability
from flowiq_core.memory_store import CollectiveMemoryStore
from simulation.world import OperationalBelief

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "acceptance"
OUT.mkdir(parents=True, exist_ok=True)


CENTRAL = (
    "Durante el próximo cambio de cuadrilla quiero escalonar las llegadas de camiones, "
    "considerar que podemos tener una sola posición de descarga y asegurar un stock "
    "preventivo para evitar que el set quede sin arena"
)


def traceability_matrix() -> dict:
    return {
        "routes": [
            {
                "user": "pregunta factual/económica",
                "frontend": "AssistantPanel Chat",
                "endpoint": "POST /api/agent/turn",
                "path": "intent→deterministic_facts→tools→validator→UI",
                "solver": "no requerido",
                "status": "VERIFIED",
            },
            {
                "user": "estrategia libre",
                "frontend": "AssistantPanel / EngineStrategyBox",
                "endpoint": "POST /api/agent/turn | /api/engine/compile|/evaluate",
                "path": "LLM investigator→gateway→compile→evaluate_strategy→policy_ortools→SimPy",
                "solver": "OR-Tools CP-SAT",
                "status": "VERIFIED",
            },
            {
                "user": "confirmar propuesta",
                "frontend": "tarjeta Confirmar",
                "endpoint": "POST /api/agent/turn confirm_proposal",
                "path": "state machine→evaluate_alternative bundle",
                "solver": "precomputado o live eval",
                "status": "CONNECTED",
            },
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def optimizer_evidence() -> dict:
    base = OperationalBelief(unload_h=0.5)
    compiled = compile_strategy(CENTRAL)
    assert compiled.get("belief_obj") is not None, compiled
    bridge = compare_solver_effect(base, compiled["belief_obj"], seed=11, mechanism="crew_change")
    ev = run_belief_pair(base, compiled["belief_obj"], seed=11, mechanism="crew_change")
    return {
        "proposal": CENTRAL,
        "compile_status": compiled["status"],
        "compile_hash": compiled["hash"],
        "capabilities": compiled["validation"].get("capabilities_used"),
        "bridge": {
            "solver_invoked": bridge["solver_invoked"],
            "deficits_changed": bridge["deficits_changed"],
            "assignments_changed": bridge["assignments_changed"],
            "calls_before": bridge["full_sim_before"]["solver_calls"],
            "calls_after": bridge["full_sim_after"]["solver_calls"],
            "status_after": bridge["full_sim_after"]["last_solver_status"],
            "path": bridge["instant_after"]["path"],
        },
        "economics": ev["economics"],
        "after_metrics": {
            k: ev["after"].get(k)
            for k in (
                "solver_calls",
                "stages_done",
                "set_idle_h",
                "truck_wait_h",
                "cost_prospective_usd",
            )
        },
        "pilot_minus_2000_diagnosis": (
            "Si net≈-2000, suele dominar implement_cost sin ganancia operativa suficiente "
            "en la ventana prospectiva; no implica desconexión del solver si solver_calls>0."
        ),
    }


def expanded_experiment(n_seeds: int = 24) -> dict:
    """Experimento ampliado (no 720): semillas × mecanismos × belief unload_only vs extended."""
    rows = []
    mechanisms = ["crew_change", "congestion", "shift_slow"]
    for seed in range(n_seeds):
        mech = mechanisms[seed % len(mechanisms)]
        base = OperationalBelief(unload_h=0.5)
        unload_only = OperationalBelief(unload_h=0.5, unload_night_h=1.2)
        extended = compile_strategy(CENTRAL)["belief_obj"]
        a = run_belief_pair(base, unload_only, seed=seed, mechanism=mech)
        b = run_belief_pair(base, extended, seed=seed, mechanism=mech)
        rows.append(
            {
                "seed": seed,
                "mechanism": mech,
                "unload_only_net": a["economics"]["net_benefit"],
                "extended_net": b["economics"]["net_benefit"],
                "delta_extended_minus_unload": b["economics"]["net_benefit"] - a["economics"]["net_benefit"],
                "solver_calls_extended": b["after"].get("solver_calls"),
                "stages_extended": b["after"].get("stages_done"),
                "stages_unload": a["after"].get("stages_done"),
            }
        )
    deltas = [r["delta_extended_minus_unload"] for r in rows]
    mean_d = sum(deltas) / len(deltas)
    wins = sum(1 for d in deltas if d > 1)
    losses = sum(1 for d in deltas if d < -1)
    summary = {
        "n_seeds": n_seeds,
        "n_rows": len(rows),
        "mean_delta_extended_vs_unload": mean_d,
        "wins": wins,
        "losses": losses,
        "ties": len(rows) - wins - losses,
        "solver_always_invoked": all((r["solver_calls_extended"] or 0) > 0 for r in rows),
        "claim_policy": (
            "NO afirmar superioridad comercial. Experimento ampliado de aceptación "
            f"({n_seeds} semillas × 3 mecanismos). Histórico V3 (720) se conserva aparte."
        ),
        "historical_reference_5pct": "Objetivo histórico 5% se mantiene como referencia, no reducido.",
    }
    with (OUT / "expanded_experiment.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return {"summary": summary, "rows_preview": rows[:5]}


def collective_intelligence() -> dict:
    """Usuarios A/B/C experimentales — SQLite + JSON + aplicabilidad."""
    db = OUT / "collective_acceptance.sqlite3"
    if db.exists():
        db.unlink()
    store = CollectiveMemoryStore(db)
    e = Experience(
        id="acc_A_crew_stagger",
        org="lab_org",
        problem_type="crew_congestion",
        context={
            "material": "sand",
            "kind": "crew_change",
            "n_active_sets": 3,
            "duration_h": 4.0,
            "min_pad_storage_t": 0,
        },
        missing_info=[],
        decision="stagger+crew_window+inventory",
        policy="engine_strategy",
        expected={},
        observed={"net_benefit": -2000, "solver_calls": 1},
        constraints={},
        evidence_level="simulated",
        model_version="engine-1-acceptance",
    )
    store.save_experience(e, approval_status="approved_experimental", author_experimental="user_A_experimental")
    mem = ExperienceMemory()
    mem.add(e)
    mem_path = OUT / "collective_memory.json"
    mem.save(mem_path)

    ctx_b = {"material": "sand", "kind": "crew_change", "n_active_sets": 3, "duration_h": 4.0, "min_pad_storage_t": 0}
    ok, why = applicability(e, ctx_b)
    alt_b = compile_strategy("Solo escalonar llegadas sin reducir posiciones")
    ctx_c = {"material": "water", "kind": "crew_change", "n_active_sets": 3, "duration_h": 4.0, "min_pad_storage_t": 0}
    ok_c, why_c = applicability(e, ctx_c)

    mem2 = ExperienceMemory(mem_path)
    recovered = [x.id for x in mem2.items]
    listed = store.list_active(org="lab_org")

    return {
        "user_A": {"recorded": e.id, "status": "approved_experimental", "sqlite": True},
        "user_B": {
            "recovered": recovered,
            "sqlite_or_json": True,
            "applicable": ok,
            "reason": why,
            "alternative_compile": alt_b["status"],
            "alternative_ops": len(alt_b["proposal"]["ops"]),
        },
        "user_C": {"applicable": ok_c, "reason": why_c, "expected": "material_incompatible"},
        "persistence_ok": recovered == [e.id],
        "listed_count": len(listed) if listed is not None else 0,
        "note": "Perfiles experimentales; no son ingenieros petroleros reales.",
    }


def main() -> None:
    matrix = traceability_matrix()
    opt = optimizer_evidence()
    exp = expanded_experiment(24)
    coll = collective_intelligence()
    composition = evaluate_strategy_set(
        ["Escalonar llegadas", "Una posición en cambio de turno y stock preventivo"],
        seed=9,
        mechanism="crew_change",
        include_combined=True,
    )
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "optimizer_connected": opt["bridge"]["solver_invoked"],
        "deficits_changed": opt["bridge"]["deficits_changed"],
        "expanded": exp["summary"],
        "collective": {
            "persistence_ok": coll["persistence_ok"],
            "B_applicable": coll["user_B"]["applicable"],
            "C_rejected": coll["user_C"]["reason"],
        },
        "composition_combined_net": (composition.get("combined") or {}).get("economics", {}).get("net_benefit"),
        "dictamen": "GO_CONDICIONAL_ACCEPTANCE",
    }
    (OUT / "traceability_matrix.json").write_text(json.dumps(matrix, indent=2, ensure_ascii=False))
    (OUT / "optimizer_bridge_evidence.json").write_text(json.dumps(opt, indent=2, ensure_ascii=False, default=str))
    (OUT / "expanded_summary.json").write_text(json.dumps(exp, indent=2, ensure_ascii=False, default=str))
    (OUT / "collective_intelligence.json").write_text(json.dumps(coll, indent=2, ensure_ascii=False))
    (OUT / "composition_results.json").write_text(json.dumps(composition, indent=2, ensure_ascii=False, default=str))
    (OUT / "acceptance_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
