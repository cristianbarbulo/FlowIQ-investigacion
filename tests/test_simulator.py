"""Verificación del simulador — casos pequeños calculables."""

from simulation.model import Config, Disruption, SandLogisticsSim, default_plan


def test_mass_balance_no_disruption():
    cfg = Config(horizon_h=48.0, n_trucks=10)
    sim = SandLogisticsSim(cfg, default_plan(cfg), [])
    m = sim.run()
    assert m.inadmissible == 0
    assert m.mass_balance_error_t < 1e-6
    assert all(s >= -1e-9 for s in sim.pad_stock)
    assert all(s >= -1e-9 for s in sim.depot_stock)


def test_inventory_never_negative_with_pause():
    cfg = Config(horizon_h=48.0, pad_stock0_t=300.0, n_trucks=12)
    d = Disruption(set_id=0, start_h=5.0, duration_h=4.0, kind="pause")
    sim = SandLogisticsSim(cfg, default_plan(cfg), [d])
    m = sim.run()
    assert m.inadmissible == 0
    assert all(s >= -1e-9 for s in sim.pad_stock)


def test_capacity_respected():
    cfg = Config(horizon_h=24.0, pad_storage_t=300.0, pad_stock0_t=280.0, sand_per_stage_t=50.0)
    plan = [{"set_id": 0, "pad_id": 0, "stages": 2, "start_h": 0.0}]
    sim = SandLogisticsSim(cfg, plan, [])
    m = sim.run()
    assert sim.pad_stock[0] <= cfg.pad_storage_t + 1e-6
    assert m.inadmissible == 0


def test_manual_idle_when_depots_empty():
    """Sin stock en depósitos, el set se queda sin arena y acumula idle."""
    cfg = Config(
        horizon_h=10.0,
        n_trucks=2,
        pad_stock0_t=100.0,
        depot_stock0_t=[0.0, 0.0],
        sand_per_stage_t=232.0,
        stages_per_day=8,
    )
    plan = [{"set_id": 0, "pad_id": 0, "stages": 3, "start_h": 0.0}]
    sim = SandLogisticsSim(cfg, plan, [])
    m = sim.run()
    assert m.set_idle_h > 0
    assert m.shortfalls > 0
