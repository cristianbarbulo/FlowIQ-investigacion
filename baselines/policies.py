"""Políticas de referencia sobre SandLogisticsSimV2."""

from __future__ import annotations

from simulation.model_v2 import SandLogisticsSimV2, policy_rolling as policy_ortools_rolling


def policy_none(sim: SandLogisticsSimV2) -> None:
    return


def policy_rules(sim: SandLogisticsSimV2) -> None:
    need = sim.belief.sand_per_stage_t
    for job in sim.plan:
        sid, pad = int(job["set_id"]), int(job["pad_id"])
        if sim.set_interrupted.get(sid):
            continue
        if sim.stages_done.get(sid, 0) >= sim.stages_target.get(sid, 0):
            continue
        if sim.pad_stock[pad] < 2.0 * need:
            sim.request_delivery(pad, 3.0 * need, priority=0)


def policy_rolling(sim: SandLogisticsSimV2) -> None:
    """Alias del rolling V2 (cobertura por ciclo creído)."""
    policy_ortools_rolling(sim)
