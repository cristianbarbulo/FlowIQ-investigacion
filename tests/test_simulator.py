"""Verificación del simulador V2 — casos pequeños."""

from simulation.model_v2 import Config, Disruption, SandLogisticsSimV2, default_plan, policy_rolling
from simulation.world import OperationalBelief, TrueWorld


def test_mass_balance_no_disruption():
    cfg = Config(horizon_h=48.0, n_trucks=6)
    tw = TrueWorld(mechanism="fixed", seed=1)
    sim = SandLogisticsSimV2(cfg, default_plan(8), OperationalBelief(), tw, [], seed=1, policy=policy_rolling)
    m = sim.run()
    assert m.mass_balance_error_t < 1e-6
    assert all(s >= -1e-9 for s in sim.pad_stock)
    assert all(s >= -1e-9 for s in sim.depot_stock)


def test_inventory_never_negative_with_pause():
    cfg = Config(horizon_h=48.0, pad_stock0_t=300.0, n_trucks=12)
    d = Disruption(set_id=0, start_h=5.0, duration_h=4.0, kind="pause")
    tw = TrueWorld(mechanism="fixed", seed=2)
    sim = SandLogisticsSimV2(cfg, default_plan(8), OperationalBelief(), tw, [d], seed=2, policy=policy_rolling)
    m = sim.run()
    assert all(s >= -1e-9 for s in sim.pad_stock)
    assert m.set_interrupt_h >= 3.5


def test_capacity_respected():
    cfg = Config(horizon_h=24.0, pad_storage_t=300.0, pad_stock0_t=280.0)
    belief = OperationalBelief(sand_per_stage_t=50.0)
    plan = [{"set_id": 0, "pad_id": 0, "stages": 2, "start_h": 0.0}]
    tw = TrueWorld(mechanism="fixed", seed=3)
    sim = SandLogisticsSimV2(cfg, plan, belief, tw, [], seed=3, policy=policy_rolling)
    m = sim.run()
    assert sim.pad_stock[0] <= cfg.pad_storage_t + 1e-6


def test_manual_idle_when_depots_empty():
    cfg = Config(horizon_h=10.0, n_trucks=2, pad_stock0_t=100.0, depot_stock0_t=[0.0, 0.0])
    belief = OperationalBelief(sand_per_stage_t=232.0, stages_per_day=8.0)
    plan = [{"set_id": 0, "pad_id": 0, "stages": 3, "start_h": 0.0}]
    tw = TrueWorld(mechanism="fixed", seed=4)
    sim = SandLogisticsSimV2(cfg, plan, belief, tw, [], seed=4, policy=policy_rolling)
    m = sim.run()
    assert m.set_idle_h > 0
    assert m.shortfalls > 0
