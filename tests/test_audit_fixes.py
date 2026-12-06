"""Tests por hallazgo de auditoría — etapa 2."""

import numpy as np

from simulation.model_v2 import Config, Disruption, SandLogisticsSimV2, default_plan, policy_rolling
from simulation.world import ObservationLog, OperationalBelief, TrueWorld


def _sim(tw=None, disruptions=None, belief=None):
    cfg = Config(horizon_h=48.0, n_trucks=6)
    tw = tw or TrueWorld(mechanism="fixed", seed=1)
    belief = belief or OperationalBelief()
    sim = SandLogisticsSimV2(cfg, default_plan(8), belief, tw, disruptions or [], seed=1, policy=policy_rolling)
    return sim


def test_no_future_disruption_duration_before_end():
    d = Disruption(set_id=0, start_h=10.0, duration_h=5.0, kind="pause")
    sim = _sim(disruptions=[d])
    # correr solo hasta justo después del start
    sim.env.process(sim._apply_disruption(d))
    # usar run parcial: ejecutar procesos hasta t=10.1
    for job in sim.plan:
        sim.env.process(sim._run_set(job))
    sim.env.process(sim._dispatcher())
    sim.env.run(until=10.1)
    obs = sim.observations_as_of(10.1)
    assert any(e["kind"] == "pause" for e in obs.disruption_starts)
    assert not any(e.get("duration_h") == 5.0 for e in obs.disruption_starts)
    # duration only on ends
    assert all("duration_h" not in e for e in obs.disruption_starts)


def test_order_coalesce_and_transit_discount():
    sim = _sim()
    sim.env.process(sim._run_set(sim.plan[0]))
    sim.env.process(sim._dispatcher())
    # forzar gap
    sim.pad_stock[0] = 0.0
    assert sim.request_delivery(0, 500, priority=0) is True
    pending = sim._pending_by_pad[0]
    # segundo pedido no debe duplicar si ya está cubierto por pendiente
    assert sim.request_delivery(0, 500, priority=0) is False
    assert abs(sim._pending_by_pad[0] - pending) < 1e-9


def test_mass_balance_and_full_cycle():
    sim = _sim()
    m = sim.run()
    assert m.mass_balance_error_t < 1e-6
    assert m.inadmissible == 0
    assert m.truck_km > 0


def test_set_interrupted_not_busy():
    d = Disruption(set_id=0, start_h=1.0, duration_h=3.0, kind="pause")
    sim = _sim(disruptions=[d])
    m = sim.run()
    assert m.set_interrupt_h >= 2.5
    # idle logístico es independiente; puede ser 0 si hay stock
    assert m.set_interrupt_h > 0


def test_pending_stages_counted():
    cfg = Config(horizon_h=12.0, n_trucks=2)
    tw = TrueWorld(mechanism="fixed", n_trucks_override=2, seed=2)
    sim = SandLogisticsSimV2(cfg, default_plan(20), OperationalBelief(), tw, [], seed=2, policy=policy_rolling)
    m = sim.run()
    assert m.stages_pending > 0
    assert m.cost_with_pending_usd >= m.cost_usd


def test_observation_filter_hides_future_unloads():
    sim = _sim()
    sim.run()
    mid = 20.0
    obs = sim.observations_as_of(mid)
    assert all(e["t_end"] <= mid + 1e-9 for e in obs.unload_events)
    assert len(obs.unload_events) < len(sim.obs.unload_events) or mid >= sim.cfg.horizon_h


def test_advance_differs_from_pause():
    pause = Disruption(0, 5.0, 4.0, "pause")
    adv = Disruption(0, 5.0, 4.0, "advance")
    sp = _sim(disruptions=[pause])
    sa = _sim(disruptions=[adv])
    mp, ma = sp.run(), sa.run()
    assert mp.set_interrupt_h > ma.set_interrupt_h


def test_true_world_not_in_belief():
    tw = TrueWorld(mechanism="shift_slow", seed=0)
    b = OperationalBelief(unload_h=0.5)
    # creencia no cambia sola
    assert b.unload_h == 0.5
    u_night = tw.true_unload_h(20.0, 1, np.random.default_rng(0))
    u_day = tw.true_unload_h(12.0, 1, np.random.default_rng(0))
    assert u_night > u_day
