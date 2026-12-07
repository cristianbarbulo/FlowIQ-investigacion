"""Margen de error 0: recommend → evaluate ≡ replay local, campo a campo."""

from __future__ import annotations

import math

import pytest
from fastapi.testclient import TestClient

from api.main import _bundle, app
from experiments.run_lab_v3 import prospective_replay
from experiments.scenarios_v2 import scenario as lab_scenario
from flowiq_core.criteria import belief_from_profile_case
from flowiq_core.economics import opportunity_net_benefit
from simulation.world import OperationalBelief

client = TestClient(app)
SCENARIOS = ["A_mejora", "B_incompatible", "C_sin_mejora"]
PROFILES = ["sim_continuity", "sim_cost", "sim_conservative", "sim_explorer"]
METRIC_KEYS = [
    "cost_prospective_usd",
    "stages_done",
    "stages_pending",
    "set_idle_h",
    "truck_wait_h",
    "deliveries",
    "solver_calls",
    "last_solver_status",
    "inadmissible",
]


def _eq(a, b, path: str):
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None:
            assert a is b, f"{path}: {a!r} != {b!r}"
            return
        if isinstance(a, float) and math.isnan(a) and isinstance(b, float) and math.isnan(b):
            return
        assert abs(float(a) - float(b)) == 0.0, f"{path}: {a!r} != {b!r}"
    else:
        assert a == b, f"{path}: {a!r} != {b!r}"


def _belief_same(a: OperationalBelief, b: OperationalBelief) -> bool:
    return (
        a.unload_h == b.unload_h
        and a.unload_night_h == b.unload_night_h
        and a.discharge_positions == b.discharge_positions
        and a.stagger_min_gap_h == b.stagger_min_gap_h
        and a.inventory_safety_stages == b.inventory_safety_stages
        and a.congestion_per_truck_h == b.congestion_per_truck_h
        and list(a.crew_capacity_windows or []) == list(b.crew_capacity_windows or [])
    )


@pytest.mark.parametrize("scenario_id", SCENARIOS)
@pytest.mark.parametrize("profile_id", PROFILES)
def test_recommend_evaluate_replay_exact(scenario_id, profile_id):
    rec = client.get(
        "/api/criteria/recommend",
        params={"scenario_id": scenario_id, "profile_id": profile_id},
    )
    assert rec.status_code == 200
    p = rec.json()["case_params"]

    payload = {
        "scenario_id": scenario_id,
        "profile_id": profile_id,
        "unload_h": p["unload_h"],
        "unload_night_h": p.get("unload_night_h"),  # null explícito debe respetarse
        "discharge_positions": p.get("discharge_positions"),
        "stagger_min_gap_h": p.get("stagger_min_gap_h"),
        "inventory_safety_stages": p.get("inventory_safety_stages"),
        "congestion_per_truck_h": p.get("congestion_per_truck_h"),
        "crew_window_start_h": p.get("crew_window_start_h"),
        "crew_window_end_h": p.get("crew_window_end_h"),
        "crew_window_positions": p.get("crew_window_positions"),
    }
    ev = client.post("/api/evaluations", json=payload)
    assert ev.status_code == 200, ev.text
    r = ev.json()

    ba = r["belief_after"]
    _eq(ba["unload_h"], p["unload_h"], "belief.unload_h")
    _eq(ba.get("unload_night_h"), p.get("unload_night_h"), "belief.unload_night_h")
    _eq(ba.get("discharge_positions"), p.get("discharge_positions", 2), "belief.positions")
    _eq(ba.get("stagger_min_gap_h"), p.get("stagger_min_gap_h"), "belief.stagger")
    _eq(ba.get("inventory_safety_stages"), p.get("inventory_safety_stages"), "belief.safety")
    _eq(ba.get("congestion_per_truck_h"), p.get("congestion_per_truck_h"), "belief.congestion")

    lab_id = _bundle()["scenarios"][scenario_id]["lab_scenario_id"]
    sc = lab_scenario(lab_id)
    b0 = OperationalBelief(unload_h=0.5)
    levers = {
        k: p.get(k)
        for k in (
            "discharge_positions",
            "stagger_min_gap_h",
            "inventory_safety_stages",
            "congestion_per_truck_h",
            "crew_window_start_h",
            "crew_window_end_h",
            "crew_window_positions",
        )
    }
    b1 = belief_from_profile_case(b0, p["unload_h"], p.get("unload_night_h"), levers)
    implement = 0.0 if _belief_same(b0, b1) else 2000.0
    local_before = prospective_replay(sc, b0, b0, 0.0, t_change=0.0)
    local_after = prospective_replay(sc, b0, b1, implement, t_change=0.0)

    for k in METRIC_KEYS:
        _eq(local_before.get(k), r["before"].get(k), f"before.{k}")
        _eq(local_after.get(k), r["after"].get(k), f"after.{k}")

    econ = opportunity_net_benefit(
        local_before["cost_prospective_usd"],
        local_after["cost_prospective_usd"] - implement,
        implement,
    )
    _eq(econ["net_benefit"], r["economics"]["net_benefit"], "economics.net_benefit")
    _eq(econ["gross_saving"], r["economics"]["gross_saving"], "economics.gross_saving")
    _eq(implement, r["economics"]["implement_cost"], "economics.implement_cost")
    assert r["t_change"] == 0.0
    assert r["solver"]["name"].startswith("OR-Tools")
    assert r["after"]["last_solver_status"] in {"OPTIMAL", "FEASIBLE"}


def test_twelve_cases_all_distinct_nets_within_scenario_A():
    nets = []
    for pid in PROFILES:
        p = client.get(
            "/api/criteria/recommend",
            params={"scenario_id": "A_mejora", "profile_id": pid},
        ).json()["case_params"]
        r = client.post(
            "/api/evaluations",
            json={
                "scenario_id": "A_mejora",
                "profile_id": pid,
                "unload_h": p["unload_h"],
                "unload_night_h": p.get("unload_night_h"),
                "discharge_positions": p.get("discharge_positions"),
                "stagger_min_gap_h": p.get("stagger_min_gap_h"),
                "inventory_safety_stages": p.get("inventory_safety_stages"),
                "congestion_per_truck_h": p.get("congestion_per_truck_h"),
                "crew_window_start_h": p.get("crew_window_start_h"),
                "crew_window_end_h": p.get("crew_window_end_h"),
                "crew_window_positions": p.get("crew_window_positions"),
            },
        ).json()
        nets.append(r["economics"]["net_benefit"])
    assert len(set(nets)) == 4, nets


def test_null_night_not_replaced_by_scenario_default():
    """Regresión: unload_night_h=null no debe caer en belief_after del escenario."""
    r = client.post(
        "/api/evaluations",
        json={
            "scenario_id": "A_mejora",
            "unload_h": 0.5,
            "unload_night_h": None,
            "discharge_positions": 2,
        },
    ).json()
    assert r["belief_after"]["unload_night_h"] is None
