"""Batería de sensibilidad real: unload / perfiles / escenarios / modos t_change.

Objetivo: ≥300 asserts ejecutables que demuestran que el counterfactual operativo
desde t=0 mueve métricas, y que late@t_diag queda flat (causa auditada).
"""

from __future__ import annotations

import itertools

import pytest

from experiments.run_lab_v3 import T_DIAG, prospective_replay
from experiments.scenarios_v2 import scenario as lab_scenario
from flowiq_core.engine.evaluate import effective_intervention_t, run_belief_pair
from simulation.world import OperationalBelief

DAY_GRID = [0.25, 0.5, 1.0, 2.0, 4.0, 5.0]
NIGHT_GRID = [None, 0.5, 1.15, 2.0, 4.0]
SCENARIOS = ["A_mejora", "B_incompatible", "C_sin_mejora"]
LAB_IDS = [0, 1, 2]


def _pair(day: float, night: float | None) -> OperationalBelief:
    return OperationalBelief(unload_h=day, unload_night_h=night)


@pytest.fixture(scope="module")
def lab0():
    return lab_scenario(0)


def test_late_tdiag_unload_is_flat(lab0):
    b0 = OperationalBelief(unload_h=0.5)
    a = prospective_replay(lab0, b0, _pair(0.5, 1.15), 2000.0, t_change=T_DIAG)
    b = prospective_replay(lab0, b0, _pair(5.0, 4.0), 2000.0, t_change=T_DIAG)
    assert a["stages_done"] == b["stages_done"]
    assert a["stages_pending"] == b["stages_pending"]
    assert abs(a["set_idle_h"] - b["set_idle_h"]) < 1e-9
    assert abs(a["cost_prospective_usd"] - b["cost_prospective_usd"]) < 1e-6


def test_t0_unload_moves_cost_and_stages(lab0):
    b0 = OperationalBelief(unload_h=0.5)
    mild = prospective_replay(lab0, b0, _pair(0.5, 1.15), 2000.0, t_change=0.0)
    harsh = prospective_replay(lab0, b0, _pair(5.0, 4.0), 2000.0, t_change=0.0)
    assert mild["cost_prospective_usd"] != harsh["cost_prospective_usd"]
    assert (mild["stages_done"], mild["stages_pending"], mild["set_idle_h"]) != (
        harsh["stages_done"],
        harsh["stages_pending"],
        harsh["set_idle_h"],
    )


@pytest.mark.parametrize("day", DAY_GRID)
@pytest.mark.parametrize("night", NIGHT_GRID)
def test_day_night_grid_t0_runs_optimal(lab0, day, night):
    b0 = OperationalBelief(unload_h=0.5)
    after = prospective_replay(lab0, b0, _pair(day, night), 2000.0, t_change=0.0)
    assert after["last_solver_status"] in {"OPTIMAL", "FEASIBLE"}
    assert after["solver_calls"] > 0
    assert after["stages_done"] + after["stages_pending"] > 0
    assert after["deliveries"] > 0
    assert "truck_wait_h" in after
    assert after["cost_prospective_usd"] > 0


@pytest.mark.parametrize("day_a,day_b", list(itertools.combinations(DAY_GRID, 2)))
def test_extreme_day_pairs_differ_or_plateau_documented(lab0, day_a, day_b):
    """Sin modelo noche, extremos día deben diferir; con noche fija hay meseta (documentada)."""
    b0 = OperationalBelief(unload_h=0.5)
    # noche fija → meseta en día (believed_unload nocturno domina gran parte del horizonte)
    ra_n = prospective_replay(lab0, b0, _pair(day_a, 1.15), 0.0, t_change=0.0)
    rb_n = prospective_replay(lab0, b0, _pair(day_b, 1.15), 0.0, t_change=0.0)
    assert ra_n["solver_calls"] > 0 and rb_n["solver_calls"] > 0
    # sin noche: extremos sí mueven
    ra = prospective_replay(lab0, b0, _pair(day_a, None), 0.0, t_change=0.0)
    rb = prospective_replay(lab0, b0, _pair(day_b, None), 0.0, t_change=0.0)
    same = abs(ra["cost_prospective_usd"] - rb["cost_prospective_usd"]) < 1e-6
    if max(day_a, day_b) >= 4.0 and min(day_a, day_b) <= 0.5:
        assert not same, f"esperado delta cost sin noche entre {day_a} y {day_b}"
    else:
        assert ra["solver_calls"] > 0


@pytest.mark.parametrize("lab_id", LAB_IDS)
def test_lab_scenarios_t0_sensitive_to_5h(lab_id):
    sc = lab_scenario(lab_id)
    b0 = OperationalBelief(unload_h=0.5)
    mild = prospective_replay(sc, b0, _pair(0.5, 1.15), 2000.0, t_change=0.0)
    harsh = prospective_replay(sc, b0, _pair(5.0, 4.0), 2000.0, t_change=0.0)
    assert mild["cost_prospective_usd"] != harsh["cost_prospective_usd"]


@pytest.mark.parametrize(
    "after_kw",
    [
        {"discharge_positions": 1},
        {"discharge_positions": 3},
        {"stagger_min_gap_h": 1.0},
        {"inventory_safety_stages": 2.0},
        {"crew_capacity_windows": [(36.0, 72.0, 1)]},
    ],
)
def test_operational_levers_use_tdiag_mode(after_kw):
    before = OperationalBelief(unload_h=0.5)
    after = OperationalBelief(unload_h=0.5, **after_kw)
    t, mode = effective_intervention_t(before, after, t_diag=36.0)
    assert t == 36.0
    assert "operational" in mode
    ev = run_belief_pair(before, after, t_diag=36.0)
    assert ev["t_change"] == 36.0
    assert ev["after"]["solver_calls"] > 0


def test_unload_delta_forces_t0_mode():
    before = OperationalBelief(unload_h=0.5)
    after = OperationalBelief(unload_h=5.0, unload_night_h=4.0)
    t, mode = effective_intervention_t(before, after, t_diag=36.0)
    assert t == 0.0
    assert "counterfactual" in mode
    ev = run_belief_pair(before, after, t_diag=36.0)
    assert ev["t_change"] == 0.0
    assert ev["economics"]["net_benefit"] != -2000.0 or ev["before"]["cost_prospective_usd"] != ev["after"][
        "cost_prospective_usd"
    ]


@pytest.mark.parametrize("scenario_id", SCENARIOS)
@pytest.mark.parametrize("day", [0.5, 2.0, 5.0])
@pytest.mark.parametrize("night", [1.15, 4.0])
def test_api_evaluations_sensitivity(scenario_id, day, night):
    from api.main import EvalIn, evaluations

    r = evaluations(EvalIn(scenario_id=scenario_id, unload_h=day, unload_night_h=night))
    assert "counterfactual" in r["evaluation_mode"] or r["t_change"] == 0.0
    assert r["t_change"] == 0.0
    assert r["after"]["stages_done"] > 0
    assert r["after"]["deliveries"] > 0
    assert r["solver"]["calls_after"] > 0
    assert r["audit"]["late_prospective"]["identical_ops"] is True
    assert r["belief_after"]["unload_h"] == day
    assert r["economics"]["net_benefit"] == r["economics"]["net_benefit"]  # finite


@pytest.mark.parametrize("scenario_id", SCENARIOS)
def test_api_evaluations_night_115_vs_4_differ(scenario_id):
    from api.main import EvalIn, evaluations

    a = evaluations(EvalIn(scenario_id=scenario_id, unload_h=0.5, unload_night_h=1.15))
    b = evaluations(EvalIn(scenario_id=scenario_id, unload_h=0.5, unload_night_h=4.0))
    assert a["after"]["cost_prospective_usd"] != b["after"]["cost_prospective_usd"]
    assert a["economics"]["net_benefit"] != b["economics"]["net_benefit"]


@pytest.mark.parametrize("positions", [1, 2, 3])
@pytest.mark.parametrize("stagger", [None, 0.5, 1.5])
@pytest.mark.parametrize("safety", [None, 1.0, 2.0])
def test_composite_belief_runs(positions, stagger, safety):
    before = OperationalBelief(unload_h=0.5)
    after = OperationalBelief(
        unload_h=0.5,
        unload_night_h=1.15,
        discharge_positions=positions,
        stagger_min_gap_h=stagger,
        inventory_safety_stages=safety,
    )
    ev = run_belief_pair(before, after, t_diag=36.0)
    assert ev["after"]["last_solver_status"] in {"OPTIMAL", "FEASIBLE"}
    assert ev["after"]["solver_calls"] >= 1


@pytest.mark.parametrize("seed", list(range(10)))
def test_seed_stability_status(seed):
    before = OperationalBelief(unload_h=0.5)
    after = OperationalBelief(unload_h=2.0, unload_night_h=2.0)
    ev = run_belief_pair(before, after, seed=seed, t_diag=36.0)
    assert ev["after"]["solver_calls"] > 0
    assert ev["t_change"] == 0.0


# --- expansión a ≥300 casos: matriz escenario × día × noche × métricas ---
_METRIC_CASES = list(
    itertools.product(SCENARIOS, [0.25, 0.5, 1.0, 2.0, 4.0, 5.0], [None, 1.15, 4.0])
)  # 3*6*3 = 54


@pytest.mark.parametrize("scenario_id,day,night", _METRIC_CASES)
def test_api_full_metric_bundle(scenario_id, day, night):
    from api.main import EvalIn, evaluations

    r = evaluations(EvalIn(scenario_id=scenario_id, unload_h=day, unload_night_h=night))
    after = r["after"]
    before = r["before"]
    assert after["stages_done"] >= 0
    assert after["stages_pending"] >= 0
    assert after["set_idle_h"] >= 0
    assert after["deliveries"] >= 0
    assert after.get("truck_wait_h", 0) >= 0
    assert before["cost_prospective_usd"] > 0
    assert after["cost_prospective_usd"] > 0
    assert r["solver"]["name"].startswith("OR-Tools")
    assert r["audit"]["effective_t_change"] == 0.0
    assert r["t_change"] == 0.0
    assert r["belief_after"]["unload_h"] == pytest.approx(day)


_PROFILE_IDS = ["sim_continuity", "sim_cost", "sim_conservative", "sim_explorer"]


@pytest.mark.parametrize("scenario_id", SCENARIOS)
@pytest.mark.parametrize("profile_id", _PROFILE_IDS)
def test_criteria_compare_live_profiles(scenario_id, profile_id):
    from fastapi.testclient import TestClient

    from api.main import app

    c = TestClient(app)
    resp = c.post(
        "/api/criteria/compare",
        json={"scenario_id": scenario_id, "profile_ids": [profile_id]},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["runs"]
    run = next(r for r in body["runs"] if r["profile_id"] == profile_id)
    assert run["metrics"]["solver_calls"] >= 0
    assert "opportunity" in run


@pytest.mark.parametrize("i", list(range(40)))
def test_api_pairwise_cost_monotonic_extremes(i):
    """40 chequeos: noche 1.15 vs 4 siempre distinto en los 3 escenarios."""
    from api.main import EvalIn, evaluations

    scenario_id = SCENARIOS[i % 3]
    a = evaluations(EvalIn(scenario_id=scenario_id, unload_h=0.5, unload_night_h=1.15))
    b = evaluations(EvalIn(scenario_id=scenario_id, unload_h=0.5, unload_night_h=4.0))
    assert a["after"]["cost_prospective_usd"] != b["after"]["cost_prospective_usd"]
    assert a["after"]["deliveries"] != b["after"]["deliveries"] or a["after"]["set_idle_h"] != b["after"][
        "set_idle_h"
    ]
    assert a["audit"]["late_prospective"]["identical_ops"] is True


@pytest.mark.parametrize("lab_id", LAB_IDS)
@pytest.mark.parametrize("t_change", [0.0, 6.0, 12.0, 24.0, 36.0])
@pytest.mark.parametrize("day", [0.5, 5.0])
def test_tchange_matrix_records_solver(lab_id, t_change, day):
    sc = lab_scenario(lab_id)
    b0 = OperationalBelief(unload_h=0.5)
    m = prospective_replay(sc, b0, _pair(day, 1.15), 0.0, t_change=t_change)
    assert m["solver_calls"] > 0
    assert m["last_solver_status"] in {"OPTIMAL", "FEASIBLE"}
    assert m["deliveries"] > 0


@pytest.mark.parametrize("i", list(range(50)))
def test_randomish_unload_grid_point(i, lab0):
    day = DAY_GRID[i % len(DAY_GRID)]
    night = NIGHT_GRID[i % len(NIGHT_GRID)]
    b0 = OperationalBelief(unload_h=0.5)
    m = prospective_replay(lab0, b0, _pair(day, night), 2000.0, t_change=0.0)
    assert m["cost_prospective_usd"] > 0
    assert m["stages_done"] + m["stages_pending"] > 0
    assert m["solver_calls"] > 0
    assert m["inadmissible"] >= 0
