"""24 escenarios del piloto ciego — familias fijadas en EXPERIMENT_PROTOCOL_V3.md."""

from __future__ import annotations

from simulation.model_v2 import Config, Disruption
from simulation.world import TrueWorld

SEED0 = 20261206


def scenario(i: int) -> dict:
    """i in 0..23. Pares = desarrollo; impares = evaluación."""
    cfg = Config(horizon_h=72.0, n_trucks=8)
    disruptions = [Disruption(set_id=i % 3, start_h=20.0, duration_h=4.0, kind="pause")]
    if i <= 7:
        # supuesto incorrecto
        mechs = ["shift_slow", "congestion", "crew_change", "shift_slow", "congestion", "crew_change", "shift_slow", "congestion"]
        tw = TrueWorld(mechanism=mechs[i], label_family="wrong_assumption", seed=SEED0 + i)
    elif i <= 15:
        j = i - 8
        alts = [
            TrueWorld(mechanism="few_trucks", n_trucks_override=3, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="low_stock", depot_stock_scale=0.25, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="far", distance_scale=1.8, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="noise", noise_sd=0.12, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="tight_pad", pad_storage_t=280.0, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="few_trucks", n_trucks_override=4, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="low_stock", depot_stock_scale=0.35, label_family="alt_cause", seed=SEED0 + i),
            TrueWorld(mechanism="far", distance_scale=1.5, label_family="alt_cause", seed=SEED0 + i),
        ]
        tw = alts[j]
    else:
        j = i - 16
        # modelo adecuado (unload fijo correcto); ruido leve permitido
        if j % 2 == 0:
            tw = TrueWorld(mechanism="fixed", label_family="adequate", seed=SEED0 + i)
        else:
            tw = TrueWorld(mechanism="noise", noise_sd=0.04, label_family="adequate", seed=SEED0 + i)
    return {
        "id": i,
        "split": "dev" if i % 2 == 0 else "eval",
        "cfg": cfg,
        "true_world": tw,
        "disruptions": disruptions,
        "t_diag": 36.0,
    }
