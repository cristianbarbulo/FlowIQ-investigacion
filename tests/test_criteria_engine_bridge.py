"""Criterio humano abierto → Engineering Engine (sin hardcode de ejemplos de demo)."""

from __future__ import annotations

from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.strategy import parse_natural_strategy


def test_ambiguous_triple_afternoon_not_keep_model():
    p = parse_natural_strategy("Probar descarga triple a la tarde")
    assert p.interpretation_kind == "ambiguous"
    assert p.clarifying_questions
    assert not any(o.op.value == "KEEP_CURRENT_MODEL" for o in p.ops)
    c = compile_strategy("Probar descarga triple a la tarde")
    assert c["status"] == "AMBIGUOUS"


def test_crew_one_position():
    p = parse_natural_strategy("Reducir a una posición durante el cambio de cuadrilla")
    assert any(o.op.value == "SET_AVAILABILITY_WINDOW" for o in p.ops)
    assert any(o.positions == 1 for o in p.ops)


def test_stagger():
    p = parse_natural_strategy("Escalonar las llegadas de camiones")
    assert any(o.parameter == "stagger_min_gap_h" for o in p.ops)


def test_inventory():
    p = parse_natural_strategy("Aumentar el stock preventivo")
    assert any(o.parameter == "inventory_safety_stages" for o in p.ops)


def test_combined_three():
    p = parse_natural_strategy(
        "Reducir a una posición en cambio de cuadrilla, escalonar llegadas y aumentar stock preventivo"
    )
    kinds = {o.op.value for o in p.ops}
    assert "SET_AVAILABILITY_WINDOW" in kinds
    assert "SET_DISPATCH_POLICY" in kinds
    assert "SET_INVENTORY_POLICY" in kinds


def test_unsupported_water_fracture():
    p = parse_natural_strategy("Simular logística de agua completa y cuadrillas de fractura completa")
    assert p.interpretation_kind == "unsupported"


def test_clarified_triple_positions():
    p = parse_natural_strategy("Tres posiciones de descarga por la tarde")
    assert p.ops
    assert any(o.positions == 3 for o in p.ops)
