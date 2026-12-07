"""Cada perfil debe cargar parámetros distintos y producir resultados distintos."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from experiments.run_criteria_compare import run_scenario

client = TestClient(app)
PROFILES = ["sim_continuity", "sim_cost", "sim_conservative", "sim_explorer"]


def test_four_profiles_distinct_costs_in_compare():
    r = run_scenario(0, "A_mejora")
    costs = [x["metrics"]["cost_prospective_usd"] for x in r["runs"]]
    assert len(set(costs)) == 4


@pytest.mark.parametrize("profile_id", PROFILES)
def test_recommend_returns_case_params(profile_id):
    r = client.get("/api/criteria/recommend", params={"scenario_id": "A_mejora", "profile_id": profile_id})
    assert r.status_code == 200
    body = r.json()
    assert body["case_params"]["unload_h"] > 0
    assert "discharge_positions" in body["case_params"]


def test_recommend_then_evaluate_nets_differ_across_profiles():
    nets = []
    costs = []
    for pid in PROFILES:
        rec = client.get("/api/criteria/recommend", params={"scenario_id": "A_mejora", "profile_id": pid}).json()
        p = rec["case_params"]
        ev = client.post(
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
        )
        assert ev.status_code == 200
        body = ev.json()
        nets.append(body["economics"]["net_benefit"])
        costs.append(body["after"]["cost_prospective_usd"])
    assert len(set(costs)) == 4, costs
    assert len(set(nets)) == 4, nets


def test_profiles_params_not_identical():
    params = []
    for pid in PROFILES:
        body = client.get("/api/criteria/recommend", params={"scenario_id": "A_mejora", "profile_id": pid}).json()
        params.append(tuple(sorted((k, str(v)) for k, v in body["case_params"].items())))
    assert len(set(params)) == 4
