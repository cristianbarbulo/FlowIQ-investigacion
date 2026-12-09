"""Batería L17 demo — parser, costos, A/B, abstención, calibración."""

from __future__ import annotations

import pytest

from flowiq_core.l17_demo import (
    SET_IDLE_USD_PER_H,
    arena_p50_t,
    build_demo,
    parse_program_change,
)


MESSAGES = [
    "el set 3 arranca el jueves, el PAD no está liberado",
    "Set 3 +14 h PAD B",
    "cambio de programa set3 jueves",
    "el PAD no está liberado, set 3",
    "",
    None,
]


@pytest.mark.parametrize("msg", MESSAGES)
def test_parse_always_returns_shift(msg):
    p = parse_program_change(msg) if msg is not None else parse_program_change("")
    assert p["shift_h"] == 14.0
    assert p["llm"] is False
    assert p["parser"] == "deterministic_rules"


@pytest.mark.parametrize("msg", MESSAGES)
def test_build_demo_shape(msg):
    d = build_demo(msg)
    assert d["persona"]["name"] == "Laura"
    assert "impact" in d and "options" in d
    assert d["options"]["historical"]["show"] is True
    assert d["costs_assumption"]["set_idle_usd_per_h"] == SET_IDLE_USD_PER_H
    assert "El set parado" in d["costs_assumption"]["rule"]
    assert d["calibration"]["arena_tn_per_stage_p50"] == pytest.approx(arena_p50_t())


@pytest.mark.parametrize("i", range(100))
def test_system_option_never_worse_when_shown(i):
    d = build_demo("el set 3 arranca el jueves, el PAD no está liberado")
    a = d["options"]["historical"]["metrics"]["cost_usd"]
    b = d["options"]["system"]
    noop = d["impact"]["cost_do_nothing_usd"]
    if b["show"]:
        assert b["metrics"]["cost_usd"] < a
        assert b["metrics"]["cost_usd"] < noop
        assert b.get("abstain") is False
    else:
        assert b.get("abstain") is True


@pytest.mark.parametrize("i", range(100))
def test_historical_beats_noop(i):
    d = build_demo("Set 3 +14 h")
    assert d["options"]["historical"]["metrics"]["cost_usd"] < d["impact"]["cost_do_nothing_usd"]


@pytest.mark.parametrize("i", range(100))
def test_recommended_consistent(i):
    d = build_demo("set 3 jueves")
    rec = d["recommended_option_id"]
    if d["options"]["system"]["show"]:
        assert rec == "B_sistema"
    else:
        assert rec == "A_historico"


@pytest.mark.parametrize("i", range(50))
def test_messages_ready(i):
    d = build_demo("PAD no liberado")
    assert len(d["messages_if_apply"]) >= 2
    assert all(m["body"] for m in d["messages_if_apply"])


@pytest.mark.parametrize("i", range(50))
def test_lanes_three(i):
    d = build_demo("set 3")
    assert len(d["impact"]["lanes"]) == 3
    assert {x["id"] for x in d["impact"]["lanes"]} == {"set", "sand", "crew"}


@pytest.mark.parametrize("shift_word", ["jueves", "+14", "14 h", "no está liberado"])
def test_trigger_words(shift_word):
    p = parse_program_change(f"aviso: {shift_word}")
    assert p["shift_h"] == 14.0


@pytest.mark.parametrize("i", range(80))
def test_honesty_block(i):
    d = build_demo("set 3")
    assert "Adjunto IV" in d["honesty"]["real_public"]
    assert "SIMULATED" not in d["honesty"]["real_public"]
    assert "Google Maps" in d["honesty"]["not_included"] or "Maps" in d["honesty"]["not_included"]
    assert "Entre Ríos" in d["honesty"]["reference"] or "70" in d["honesty"]["reference"]
    assert any(s["id"] == "planeta_camion_er" for s in d["sources_used"])
    assert any(s["id"] == "adjunto_iv" for s in d["sources_used"])
    assert d["calibration"]["travel_h_observed_lo"] == 70.0
    assert d["calibration"]["travel_h_observed_hi"] == 75.0


@pytest.mark.parametrize("i", range(10))
def test_arena_p50_positive(i):
    assert arena_p50_t() > 100
