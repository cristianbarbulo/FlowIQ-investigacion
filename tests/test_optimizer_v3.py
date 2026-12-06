"""V3: el solver debe ejecutarse realmente y el belief no ve TrueWorld."""

from __future__ import annotations

from experiments.scenarios_v2 import scenario
from optimization.cpsat_planner import plan_depot_pad_loads
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief


def test_cpsat_returns_optimal_on_toy():
    r = plan_depot_pad_loads(
        [60.0, 30.0, 0.0],
        [500.0, 400.0],
        [[40.0, 70.0, 110.0], [90.0, 50.0, 35.0]],
        30.0,
        8,
    )
    assert r.status in ("OPTIMAL", "FEASIBLE")
    assert r.assignments
    assert sum(a["tons"] for a in r.assignments) >= 60.0


def test_policy_ortools_invokes_solver():
    sc = scenario(0)
    belief = OperationalBelief(unload_h=0.5)
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(8),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=1,
        policy=policy_ortools,
    )
    m = sim.run()
    assert m.solver_calls > 0
    assert m.solver_optimal + m.solver_feasible + m.solver_fallback == m.solver_calls


def test_diagnosis_cannot_read_true_world_attrs_via_obs():
    sc = scenario(0)
    belief = OperationalBelief()
    sim = SandLogisticsSimV2(
        sc["cfg"],
        default_plan(6),
        belief,
        sc["true_world"],
        sc["disruptions"],
        seed=2,
        policy=policy_ortools,
    )
    sim.run()
    obs = sim.observations_as_of(36.0)
    blob = str(obs)
    assert "base_unload_h" not in blob
    assert "shift_unload_h" not in blob
    assert "TrueWorld" not in blob
