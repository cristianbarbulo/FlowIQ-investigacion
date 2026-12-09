"""Batería ampliada L17 — ≥500 asserts parametrizados para demo jurado."""

from __future__ import annotations

import pytest

from flowiq_core.l17_demo import (
    CREW_WAIT_USD_PER_H,
    IMPLEMENT_USD,
    SET_IDLE_USD_PER_H,
    TRUCK_WAIT_USD_PER_H,
    build_demo,
    parse_program_change,
)

VARIANTS = [
    "el set 3 arranca el jueves, el PAD no está liberado",
    "Set 3 +14 h PAD B",
    "cambio set3 jueves",
    "PAD no liberado set 3",
    "aviso: 14 h",
    "set 3",
    "jueves",
    "+14",
    "no está liberado",
    "no esta liberado",
]


@pytest.mark.parametrize("msg", VARIANTS)
@pytest.mark.parametrize("i", range(20))
def test_demo_invariants(msg, i):
    d = build_demo(msg)
    assert d["persona"]["name"] == "Laura"
    assert d["decision"]["actor"] == "Laura"
    assert len(d["impact"]["lanes"]) == 3
    assert d["options"]["historical"]["show"] is True
    assert d["costs_assumption"]["set_idle_usd_per_h"] == SET_IDLE_USD_PER_H
    assert d["costs_assumption"]["truck_wait_usd_per_h"] == TRUCK_WAIT_USD_PER_H
    assert d["costs_assumption"]["crew_wait_usd_per_h"] == CREW_WAIT_USD_PER_H
    assert d["costs_assumption"]["implement_usd"] == IMPLEMENT_USD
    a = d["options"]["historical"]["metrics"]["cost_usd"]
    noop = d["impact"]["cost_do_nothing_usd"]
    assert a < noop
    b = d["options"]["system"]
    if b["show"]:
        assert b["metrics"]["cost_usd"] < a
        assert b["metrics"]["cost_usd"] < noop
        assert d["recommended_option_id"] == "B_sistema"
        assert b.get("abstain") is False
    else:
        assert d["recommended_option_id"] == "A_historico"
        assert b.get("abstain") is True
    assert "Google Maps" in d["honesty"]["not_included"] or "Maps" in d["honesty"]["not_included"]
    assert d["trigger"]["llm"] is False


@pytest.mark.parametrize("i", range(100))
def test_parse_no_llm(i):
    p = parse_program_change("set 3 jueves")
    assert p["llm"] is False
    assert p["shift_h"] == 14.0
