"""Políticas convencionales de replanificación — referencias competitivas."""

from __future__ import annotations

from simulation.model import SandLogisticsSim


def policy_none(sim: SandLogisticsSim) -> None:
    """A — no replanifica más allá de los pedidos que el set ya dispara."""
    return


def policy_rules(sim: SandLogisticsSim) -> None:
    """B — reglas: mantener ≥2 etapas de buffer en pads activos; priorizar sets activos."""
    need = sim.cfg.sand_per_stage_t
    for job in sim.plan:
        set_id = int(job["set_id"])
        pad_id = int(job["pad_id"])
        if not sim.set_active.get(set_id, False):
            continue
        if sim.pad_stock[pad_id] < 2.0 * need:
            sim.request_delivery(pad_id, 3.0 * need, priority=0)


def policy_rolling(sim: SandLogisticsSim) -> None:
    """C — horizonte móvil simplificado: cubrir consumo proyectado 6 h con el depósito más cercano.

    No es un MIP completo en cada tick (costo); asigna pedidos proporcionales al déficit proyectado.
    El solver OR-Tools se usa en baselines/optimizer.py para el plan de despacho al inicio de la excepción.
    """
    need = sim.cfg.sand_per_stage_t
    stage_h = 24.0 / sim.cfg.stages_per_day
    horizon = 6.0
    stages_ahead = max(1, int(horizon / stage_h))
    for job in sim.plan:
        set_id = int(job["set_id"])
        pad_id = int(job["pad_id"])
        if not sim.set_active.get(set_id, False):
            continue
        projected = stages_ahead * need
        deficit = projected - sim.pad_stock[pad_id]
        if deficit > 0:
            sim.request_delivery(pad_id, deficit, priority=0 if sim.pad_stock[pad_id] < need else 1)
