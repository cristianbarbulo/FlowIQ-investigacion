"""Score operativo a partir de métricas de simulación."""

from __future__ import annotations

import math

from flowiq_core.economics import explain_score


def score_from_metrics(m: dict, ref_cost: float | None = None) -> dict:
    """Normaliza métricas a [0,1] y arma score explicable."""
    stages_done = float(m.get("stages_done", 0))
    stages_pending = float(m.get("stages_pending", 0))
    target = stages_done + stages_pending
    compliance = stages_done / target if target > 0 else float("nan")
    idle = float(m.get("set_idle_h", 0))
    horizon = float(m.get("horizon_h", 72.0))
    continuity = max(0.0, 1.0 - idle / max(horizon, 1.0))
    cost = float(m.get("cost_with_pending_usd", float("nan")))
    if ref_cost and ref_cost > 0 and cost == cost:
        # 1 si costo ≤ ref; decae si supera
        cost_ratio = max(0.0, min(1.0, 2.0 - cost / ref_cost))
    else:
        cost_ratio = 0.5 if cost == cost else float("nan")
    util = min(1.0, float(m.get("deliveries", 0)) / max(1.0, stages_done * 2))
    stability = 1.0 if int(m.get("inadmissible", 0)) == 0 else 0.0
    out = explain_score(continuity, cost_ratio, compliance, util, stability)
    out["inputs"] = {
        "stages_done": stages_done,
        "stages_pending": stages_pending,
        "set_idle_h": idle,
        "cost_with_pending_usd": cost,
        "ref_cost": ref_cost,
    }
    return out


def evidence_quality(n_obs: int, sources_ok: int, sources_total: int) -> dict:
    coverage = sources_ok / sources_total if sources_total else 0.0
    vigency = 1.0  # lab contemporáneo
    comparability = 1.0 if n_obs >= 8 else n_obs / 8.0
    score = round(10.0 * (0.4 * coverage + 0.3 * vigency + 0.3 * comparability), 2)
    return {
        "score": score,
        "coverage": coverage,
        "vigency": vigency,
        "comparability": comparability,
        "n_obs": n_obs,
        "note": "No es probabilidad estadística",
    }
