"""Comparador de criterios — perfiles simulados, sin ranking de personas."""

from __future__ import annotations

from flowiq_core.criteria import compare_strategies, propose_for_profile, simulated_profiles
from flowiq_core.experience import ExperienceMemory
from simulation.world import ObservationLog, OperationalBelief


def test_profiles_are_labeled_simulated():
    for p in simulated_profiles():
        assert p.classification == "SIMULATED"
        assert "No representa un ingeniero real" in p.disclaimer


def test_hard_constraints_present():
    p = simulated_profiles()[0]
    assert p.hard.forbid_negative_inventory is True
    assert p.hard.max_inadmissible == 0


def test_propose_returns_reasoning():
    obs = ObservationLog(
        unload_events=[
            {
                "t_start": 1.0,
                "t_end": 2.0,
                "duration_h": 1.1,
                "pad_id": 0,
                "trucks_at_pad": 1,
                "delivered_t": 30,
                "believed_unload_h": 0.5,
            }
        ]
        * 12
    )
    belief = OperationalBelief(unload_h=0.5)
    mem = ExperienceMemory()
    p = next(x for x in simulated_profiles() if x.profile_id == "sim_conservative")
    opp, reasoning = propose_for_profile(p, obs, belief, mem)
    assert "shared_inputs" in reasoning
    assert "criterion" in reasoning
    assert "hard_constraints" in reasoning
    assert opp is not None


def test_compare_flags_no_engineer_ranking():
    runs = [
        {
            "profile_id": "a",
            "opportunity": {"classification": "none", "proposed_change": {}},
            "metrics": {
                "cost_with_pending_usd": 100.0,
                "set_idle_h": 2.0,
                "stages_pending": 0,
                "inadmissible": 0,
                "horizon_h": 72,
            },
            "score": {"constraints_ok": True},
            "reasoning": {"shared_inputs": {"n": 1}},
            "applicability_conditions": {},
            "stops_being_applicable_when": [],
        },
        {
            "profile_id": "b",
            "opportunity": {"classification": "candidate", "proposed_change": {"unload_h": 0.9}},
            "metrics": {
                "cost_with_pending_usd": 90.0,
                "set_idle_h": 3.0,
                "stages_pending": 0,
                "inadmissible": 0,
                "horizon_h": 72,
            },
            "score": {"constraints_ok": True},
            "reasoning": {"shared_inputs": {"n": 1}},
            "applicability_conditions": {},
            "stops_being_applicable_when": ["material"],
        },
    ]
    c = compare_strategies(runs)
    assert c["no_engineer_ranking"] is True
    assert c["best_by_cost"] == "b"
    assert c["best_by_continuity"] == "a"
    assert any(t["type"] == "objective_conflict" for t in c["tradeoffs"])
