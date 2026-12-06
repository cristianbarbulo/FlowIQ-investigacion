"""Pruebas del Engineering Engine — sin LLM."""

from __future__ import annotations

from flowiq_core.engine.compiler import compile_strategy, validate_strategy
from flowiq_core.engine.evaluate import evaluate_strategy_set, run_belief_pair
from flowiq_core.engine.registry import get_capability, list_capabilities
from flowiq_core.engine.strategy import parse_natural_strategy
from simulation.world import OperationalBelief


def test_capabilities_registry():
    caps = list_capabilities()
    assert any(c["capability_id"] == "congestion_queues" for c in caps)
    assert get_capability("water_crew_fracture_full")["status"] == "UNSUPPORTED"


def test_parse_crew_stagger_inventory():
    p = parse_natural_strategy(
        "Durante el cambio de turno una sola posición, escalonemos llegadas y stock preventivo"
    )
    assert p.ops
    assert any(o.op.value == "SET_AVAILABILITY_WINDOW" for o in p.ops)
    assert any(o.parameter == "stagger_min_gap_h" for o in p.ops)
    v = validate_strategy(p)
    assert v["status"] in ("OK", "PARTIAL")


def test_compile_and_belief_fields():
    c = compile_strategy("Escalonar llegadas y 45 minutos de descarga nocturna")
    assert c["status"] == "OK"
    b = c["belief_obj"]
    assert b.unload_night_h == 0.75
    assert b.stagger_min_gap_h == 0.25


def test_unsupported_water_full():
    c = compile_strategy("Simulá también toda la logística de agua y cuadrillas de fractura completa")
    assert "water_crew_fracture_full" in (c["validation"].get("unsupported") or []) or c["status"] != "OK"


def test_evaluate_strategy_set_runs():
    out = evaluate_strategy_set(
        ["Escalonar llegadas durante el cambio de turno con una posición"],
        seed=3,
        mechanism="crew_change",
        include_combined=False,
    )
    assert out["evaluation_horizon"] == "prospective_belief_change_at"
    assert out["alternatives"]
    assert out["alternatives"][0]["status"] == "OK"
    assert "net_benefit" in out["alternatives"][0]["economics"]


def test_belief_pair_inadmissible_not_exploding():
    b0 = OperationalBelief(unload_h=0.5)
    b1 = OperationalBelief(
        unload_h=0.5,
        discharge_positions=2,
        crew_capacity_windows=[(24.0, 28.0, 1)],
        stagger_min_gap_h=0.2,
        inventory_safety_stages=0.5,
    )
    ev = run_belief_pair(b0, b1, seed=5, mechanism="crew_change")
    assert ev["after"]["inadmissible"] >= 0
    assert ev["economics"]["net_benefit"] == ev["economics"]["net_benefit"]  # not NaN
