"""Economía determinista — sin LLM."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CostAssumptions:
    """ASSUMPTION — costos hipotéticos de laboratorio, no contractuales."""

    set_idle_usd_per_h: float = 8_000.0
    truck_wait_usd_per_h: float = 80.0
    truck_km_usd: float = 4.0
    pending_stage_usd: float = 24_000.0
    implement_change_usd: float = 2_000.0
    classification: str = "ASSUMPTION"


def opportunity_net_benefit(
    cost_original: float,
    cost_alternative: float,
    implement_cost: float,
) -> dict:
    """Beneficio neto = costo original − costo alternativo − implementación."""
    delta = cost_original - cost_alternative
    net = delta - implement_cost
    return {
        "cost_original": cost_original,
        "cost_alternative": cost_alternative,
        "implement_cost": implement_cost,
        "gross_saving": delta,
        "net_benefit": net,
        "classification": "VALIDATED_EXPERIMENTAL",
    }


def explain_score(
    continuity: float,
    cost_ratio: float,
    compliance: float,
    utilization: float,
    stability: float,
    weights: dict[str, float] | None = None,
) -> dict:
    """Score 0–10 explicable. Si falta un componente crítico, no inventa total."""
    w = weights or {
        "continuity": 0.35,
        "cost": 0.30,
        "compliance": 0.15,
        "utilization": 0.10,
        "stability": 0.10,
    }
    comps = {
        "continuity": continuity,
        "cost": cost_ratio,
        "compliance": compliance,
        "utilization": utilization,
        "stability": stability,
    }
    if any(v != v for v in comps.values()):  # NaN
        return {
            "score": None,
            "status": "no_calculable",
            "components": comps,
            "weights": w,
            "formula": "0.35*cont+0.30*cost+0.15*comp+0.10*util+0.10*stab",
        }
    total = (
        w["continuity"] * continuity
        + w["cost"] * cost_ratio
        + w["compliance"] * compliance
        + w["utilization"] * utilization
        + w["stability"] * stability
    )
    return {
        "score": round(10.0 * max(0.0, min(1.0, total)), 2),
        "status": "ok",
        "components": comps,
        "weights": w,
        "formula": "0.35*cont+0.30*cost+0.15*comp+0.10*util+0.10*stab",
    }
