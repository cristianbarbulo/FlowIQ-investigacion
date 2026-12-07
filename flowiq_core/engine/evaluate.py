"""Evaluación de estrategias tipadas — SimPy independiente, horizonte prospectivo."""

from __future__ import annotations

from typing import Any

from flowiq_core.economics import opportunity_net_benefit
from flowiq_core.engine.compiler import compile_strategy, merge_strategies
from flowiq_core.engine.strategy import StrategyProposal, parse_natural_strategy
from simulation.model_v2 import Config, SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief, TrueWorld


def belief_from_strategy(
    proposal: StrategyProposal | dict | str, base: OperationalBelief | None = None
) -> OperationalBelief:
    out = compile_strategy(proposal, base_belief=base or OperationalBelief(unload_h=0.5))
    if out.get("belief_obj") is None:
        raise ValueError(out.get("status", "compile_failed"))
    return out["belief_obj"]


def _metrics(m, implement: float = 0.0) -> dict:
    prospective = float(m.cost_after_intervention_usd) + float(implement)
    return {
        "cost_with_pending_usd": float(m.cost_with_pending_usd),
        "cost_after_intervention_usd": float(m.cost_after_intervention_usd),
        "cost_prospective_usd": prospective,
        "stages_done": int(m.stages_done),
        "stages_pending": int(m.stages_pending),
        "set_idle_h": float(m.set_idle_h),
        "truck_wait_h": float(m.truck_wait_h),
        "deliveries": int(m.deliveries),
        "inadmissible": int(m.inadmissible),
        "solver_status": m.last_solver_status,
        "replay_mode": "prospective_belief_change_at",
        "solver_calls": int(getattr(m, "solver_calls", 0) or 0),
    }


def _unload_belief_differs(before: OperationalBelief, after: OperationalBelief) -> bool:
    return before.unload_h != after.unload_h or before.unload_night_h != after.unload_night_h


def effective_intervention_t(
    before: OperationalBelief,
    after: OperationalBelief,
    t_diag: float = 36.0,
) -> tuple[float, str]:
    """Unload calibration is inert if applied only after late t_diag in this lab.

    Physical unload comes from TrueWorld; believed unload only changes planning
    (coverage_gap / cycle). On lab scenarios, switching unload after t≈6 does not
    move stages/cost. Operative counterfactual uses t=0 so the model change is real.
    Operational levers (crew/stagger/inventory/positions) keep mid-horizon t_diag.
    """
    if _unload_belief_differs(before, after):
        return 0.0, "operative_counterfactual_unload_from_t0"
    return float(t_diag), "prospective_operational_lever_at_tdiag"


def run_belief_pair(
    before: OperationalBelief,
    after: OperationalBelief,
    *,
    seed: int = 7,
    mechanism: str = "crew_change",
    t_diag: float = 36.0,
    implement_cost: float = 2000.0,
) -> dict[str, Any]:
    tw = TrueWorld(
        mechanism=mechanism,
        seed=seed,
        crew_window=(24.0, 28.0),
        crew_unload_h=1.8,
        congestion_per_truck_h=0.35,
    )
    cfg = Config(horizon_h=72.0, n_trucks=8)
    t_eff, mode = effective_intervention_t(before, after, t_diag=t_diag)

    def _run(b0: OperationalBelief, b1: OperationalBelief, impl: float) -> dict:
        # policy_ortools: CP-SAT recibe déficits derivados del belief (coverage_gap)
        sim = SandLogisticsSimV2(
            cfg,
            default_plan(8),
            b0,
            tw,
            [],
            seed=seed,
            policy=policy_ortools,
            belief_change_at=(t_eff, b1),
        )
        m = sim.run()
        out = _metrics(m, impl)
        out["solver_calls"] = int(m.solver_calls)
        out["solver_optimal"] = int(m.solver_optimal)
        out["solver_feasible"] = int(m.solver_feasible)
        out["solver_fallback"] = int(m.solver_fallback)
        out["last_solver_status"] = m.last_solver_status
        out["policy"] = "policy_ortools"
        out["t_change"] = t_eff
        out["evaluation_mode"] = mode
        return out

    before_m = _run(before, before, 0.0)
    after_m = _run(before, after, implement_cost if after is not before else 0.0)
    # same object keep → no implement
    same = (
        before.unload_h == after.unload_h
        and before.unload_night_h == after.unload_night_h
        and before.discharge_positions == after.discharge_positions
        and before.stagger_min_gap_h == after.stagger_min_gap_h
        and before.inventory_safety_stages == after.inventory_safety_stages
        and list(before.crew_capacity_windows or []) == list(after.crew_capacity_windows or [])
        and before.congestion_per_truck_h == after.congestion_per_truck_h
    )
    if same:
        after_m = _run(before, after, 0.0)

    c0 = before_m["cost_prospective_usd"]
    c1 = after_m["cost_prospective_usd"]
    econ = opportunity_net_benefit(c0, c1, 0.0 if same else implement_cost)
    # opportunity_net_benefit already subtracts implement from gross; if implement
    # already baked into c1, avoid double count:
    if not same:
        # c1 includes implement; gross = c0 - (c1 - implement); net = gross - implement = c0 - c1
        econ = {
            "cost_original": c0,
            "cost_alternative": c1,
            "implement_cost": implement_cost,
            "gross_saving": c0 - (c1 - implement_cost),
            "net_benefit": c0 - c1,
            "classification": "VALIDATED_EXPERIMENTAL",
            "note": "Prospectivo; implement incluido en alternativa",
        }
    return {
        "before": before_m,
        "after": after_m,
        "economics": econ,
        "evaluation_horizon": "prospective_belief_change_at",
        "t_change": t_eff,
        "evaluation_mode": mode,
        "audit": {
            "requested_t_diag": t_diag,
            "effective_t_change": t_eff,
            "reason": (
                "Unload belief after late t_diag does not change stages/cost in this lab; "
                "applied from t=0 as operative counterfactual."
                if mode.startswith("operative_counterfactual")
                else "Operational levers evaluated at diagnosis time."
            ),
        },
    }


def evaluate_strategy_set(
    proposals: list[StrategyProposal | dict | str],
    *,
    base: OperationalBelief | None = None,
    seed: int = 7,
    mechanism: str = "crew_change",
    implement_cost: float = 2000.0,
    include_combined: bool = True,
) -> dict[str, Any]:
    base = base or OperationalBelief(unload_h=0.5)
    results = []
    parsed: list[StrategyProposal] = []
    for i, p in enumerate(proposals):
        if isinstance(p, StrategyProposal):
            sp = p
        elif isinstance(p, dict):
            sp = StrategyProposal.model_validate(p)
        else:
            sp = parse_natural_strategy(p)
        parsed.append(sp)
        c = compile_strategy(sp, base_belief=base)
        if c.get("belief_obj") is None:
            results.append({"index": i, "status": c["status"], "validation": c["validation"], "preview": c.get("preview")})
            continue
        ev = run_belief_pair(base, c["belief_obj"], seed=seed, mechanism=mechanism, implement_cost=implement_cost)
        results.append(
            {
                "index": i,
                "status": "OK",
                "name": c["proposal"].get("name"),
                "hash": c["hash"],
                "partial": c.get("partial"),
                "economics": ev["economics"],
                "after": {
                    k: ev["after"].get(k)
                    for k in (
                        "cost_prospective_usd",
                        "stages_done",
                        "stages_pending",
                        "set_idle_h",
                        "truck_wait_h",
                        "inadmissible",
                        "solver_calls",
                        "last_solver_status",
                        "solver_status",
                        "policy",
                    )
                },
                "preview": c["preview"],
            }
        )

    combined = None
    if include_combined and len(parsed) >= 2:
        merged = merge_strategies(parsed[0], parsed[1])
        c = compile_strategy(merged, base_belief=base)
        if c.get("belief_obj") is not None:
            ev = run_belief_pair(base, c["belief_obj"], seed=seed, mechanism=mechanism, implement_cost=implement_cost)
            combined = {
                "status": "OK",
                "name": merged.name,
                "hash": c["hash"],
                "economics": ev["economics"],
                "after": {
                    k: ev["after"].get(k)
                    for k in ("cost_prospective_usd", "stages_done", "stages_pending", "set_idle_h", "truck_wait_h", "inadmissible")
                },
                "note": "A+B evaluado como unidad; no es suma de beneficios.",
            }

    baseline = run_belief_pair(base, base, seed=seed, mechanism=mechanism, implement_cost=0.0)
    return {
        "baseline": {
            "economics": baseline["economics"],
            "metrics": {
                k: baseline["after"].get(k)
                for k in ("cost_prospective_usd", "stages_done", "stages_pending", "set_idle_h", "truck_wait_h")
            },
        },
        "alternatives": results,
        "combined": combined,
        "evaluation_horizon": "prospective_belief_change_at",
        "classification": "VALIDATED_EXPERIMENTAL",
        "assumptions": ["ASSUMPTION tarifas lab", "TrueWorld solo en evaluador"],
    }
