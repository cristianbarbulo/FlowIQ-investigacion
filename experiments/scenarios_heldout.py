"""Casos retenidos NUEVOS — no son los IDs de evaluación V3 ya revelados.

Usar solo para validar correcciones posteriores al análisis de fallos.
Semilla distinta: 20261206 + 9000.
"""

from __future__ import annotations

from simulation.model_v2 import Config, Disruption
from simulation.world import TrueWorld

SEED_H = 20261206 + 9000


def heldout_scenario(i: int) -> dict:
    """i in 0..11 — 4 wrong / 4 alt / 4 adequate, todos eval-like."""
    cfg = Config(horizon_h=72.0, n_trucks=8)
    disruptions = [Disruption(set_id=i % 3, start_h=22.0, duration_h=3.5, kind="pause")]
    if i <= 3:
        mechs = ["shift_slow", "congestion", "crew_change", "congestion"]
        tw = TrueWorld(mechanism=mechs[i], label_family="wrong_assumption", seed=SEED_H + i)
    elif i <= 7:
        alts = [
            TrueWorld(mechanism="few_trucks", n_trucks_override=3, label_family="alt_cause", seed=SEED_H + i),
            TrueWorld(mechanism="low_stock", depot_stock_scale=0.3, label_family="alt_cause", seed=SEED_H + i),
            TrueWorld(mechanism="far", distance_scale=1.6, label_family="alt_cause", seed=SEED_H + i),
            TrueWorld(mechanism="noise", noise_sd=0.1, label_family="alt_cause", seed=SEED_H + i),
        ]
        tw = alts[i - 4]
    else:
        j = i - 8
        tw = TrueWorld(
            mechanism="fixed" if j % 2 == 0 else "noise",
            noise_sd=0.03,
            label_family="adequate",
            seed=SEED_H + i,
        )
    return {
        "id": 100 + i,  # numérico para seeds; etiqueta heldout vía split
        "label": f"H{i}",
        "split": "heldout",
        "cfg": cfg,
        "true_world": tw,
        "disruptions": disruptions,
        "t_diag": 36.0,
    }
