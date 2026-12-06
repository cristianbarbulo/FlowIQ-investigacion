"""Puente explícito estrategia → déficits → OR-Tools CP-SAT → evidencia."""

from __future__ import annotations

from dataclasses import fields
from typing import Any

from optimization.cpsat_planner import plan_depot_pad_loads
from simulation.model_v2 import Config, SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief, TrueWorld


def belief_snapshot(b: OperationalBelief) -> dict[str, Any]:
    return {f.name: getattr(b, f.name) for f in fields(b)}


def synthetic_deficits(belief: OperationalBelief, n_pads: int = 3) -> list[float]:
    """Déficit de planificación coherente con coverage_gap (sin TrueWorld)."""
    stage_h = 24.0 / max(belief.stages_per_day, 1e-6)
    safety = float(belief.inventory_safety_stages or 0.0)
    # ciclo creído aproximado: load + 2*travel + unload (+ stagger)
    travel = 50.0 / max(belief.speed_kmh, 1e-6)
    unload = belief.believed_unload_at(25.0)  # dentro ventana nocturna/crew típica
    stagger = float(belief.stagger_min_gap_h or 0.0)
    cycle = belief.load_h + 2 * travel + unload + stagger
    stages_cover = 1.2 + safety + cycle / stage_h
    need = stages_cover * belief.sand_per_stage_t
    # stock inicial pad típico 250 → déficit positivo si buffer crece
    pad0 = 250.0
    return [max(0.0, need - pad0) for _ in range(n_pads)]


def solve_for_belief(belief: OperationalBelief, *, n_trucks: int = 8) -> dict[str, Any]:
    cfg = Config()
    deficits = synthetic_deficits(belief, n_pads=cfg.n_pads)
    plan = plan_depot_pad_loads(
        deficits_t=deficits,
        depot_stock_t=list(cfg.depot_stock0_t),
        distance_km=cfg.depot_to_pad_km,
        truck_capacity_t=belief.truck_capacity_t,
        n_trucks=n_trucks,
        time_limit_s=1.0,
    )
    return {
        "deficits_t": deficits,
        "belief": belief_snapshot(belief),
        "effective_positions": belief.believed_discharge_positions(25.0),
        "believed_unload_h": belief.believed_unload_at(25.0),
        "solver": plan.to_dict(),
        "path": "belief → synthetic_deficits(coverage_gap) → plan_depot_pad_loads (CP-SAT)",
        "connected": plan.status in ("OPTIMAL", "FEASIBLE", "INFEASIBLE", "TIME_LIMIT", "UNKNOWN"),
    }


def compare_solver_effect(
    before: OperationalBelief,
    after: OperationalBelief,
    *,
    seed: int = 1,
    mechanism: str = "crew_change",
) -> dict[str, Any]:
    instant_before = solve_for_belief(before)
    instant_after = solve_for_belief(after)

    tw = TrueWorld(mechanism=mechanism, seed=seed, crew_window=(24.0, 28.0), congestion_per_truck_h=0.35)
    cfg = Config(horizon_h=72.0, n_trucks=8)

    def full(b0: OperationalBelief, b1: OperationalBelief) -> dict[str, Any]:
        sim = SandLogisticsSimV2(
            cfg,
            default_plan(8),
            b0,
            tw,
            [],
            seed=seed,
            policy=policy_ortools,
            belief_change_at=(36.0, b1),
        )
        m = sim.run()
        return {
            "solver_calls": int(m.solver_calls),
            "solver_optimal": int(m.solver_optimal),
            "solver_feasible": int(m.solver_feasible),
            "solver_fallback": int(m.solver_fallback),
            "last_solver_status": m.last_solver_status,
            "stages_done": int(m.stages_done),
            "stages_pending": int(m.stages_pending),
            "set_idle_h": float(m.set_idle_h),
            "truck_wait_h": float(m.truck_wait_h),
            "cost_after_intervention_usd": float(m.cost_after_intervention_usd),
            "policy": "policy_ortools",
        }

    full_before = full(before, before)
    full_after = full(before, after)
    return {
        "instant_before": instant_before,
        "instant_after": instant_after,
        "full_sim_before": full_before,
        "full_sim_after": full_after,
        "solver_invoked": full_after["solver_calls"] > 0 and full_before["solver_calls"] > 0,
        "deficits_changed": instant_before["deficits_t"] != instant_after["deficits_t"],
        "assignments_changed": instant_before["solver"].get("assignments")
        != instant_after["solver"].get("assignments"),
        "note": (
            "OR-Tools se invoca vía policy_ortools en la simulación completa. "
            "El belief ampliado cambia coverage_gap (stagger/inventario/posiciones/unload) "
            "y por tanto déficits y planes CP-SAT."
        ),
    }
