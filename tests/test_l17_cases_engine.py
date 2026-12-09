"""5 casos concretos L17 — cada pasada usa Adjunto IV + SimPy + OR-Tools."""

from __future__ import annotations

import pytest

from flowiq_core.l17_demo import CASES, arena_p50_t, build_demo, list_cases


def test_catalog_has_at_least_five():
    assert len(CASES) >= 5
    assert len(list_cases()) >= 5


@pytest.mark.parametrize("case", CASES, ids=[c.id for c in CASES])
def test_each_case_runs_full_engine(case):
    d = build_demo(case_id=case.id)
    assert d["case"]["id"] == case.id
    assert d["calibration"]["arena_tn_per_stage_p50"] == pytest.approx(arena_p50_t())
    assert "Adjunto IV" in d["calibration"]["source"]

    passes = d["engine"]["passes"]
    syst = passes["system_ortools"]
    hist = passes["historical"]
    noop = passes["noop_no_policy"]

    # SimPy siempre
    assert syst["engine"]["simulator"].startswith("SimPy")
    assert hist["engine"]["simulator"].startswith("SimPy")
    assert noop["engine"]["simulator"].startswith("SimPy")

    # OR-Tools real en pasada B
    assert syst["solver_calls"] > 0
    assert syst["last_solver_status"] in {"OPTIMAL", "FEASIBLE"}
    assert syst["engine"]["optimizer"] == "OR-Tools CP-SAT"
    assert syst["engine"]["adjunto_iv"] is True
    assert syst["engine"]["sand_per_stage_t"] == pytest.approx(arena_p50_t())

    # A/B honesty
    a = d["options"]["historical"]["metrics"]["cost_usd"]
    noop_c = d["impact"]["cost_do_nothing_usd"]
    assert a <= noop_c + 1e-6 or a < noop_c
    b = d["options"]["system"]
    if case.competent_history:
        # Caso de abstención: B no debe mostrarse como mejora falsa
        assert b["show"] is False
        assert b.get("abstain") is True
        assert d["recommended_option_id"] == "A_historico"
    else:
        assert b["show"] is True
        assert b["metrics"]["cost_usd"] < a
        assert b["metrics"]["cost_usd"] < noop_c
        assert b["metrics"]["solver_calls"] > 0
        assert d["recommended_option_id"] == "B_sistema"


@pytest.mark.parametrize("case", CASES, ids=[c.id for c in CASES])
def test_message_routes_to_case(case):
    d = build_demo(message=case.message)
    assert d["case"]["id"] == case.id
    assert d["trigger"]["shift_h"] == case.shift_h
    assert d["trigger"]["llm"] is False


def test_pipeline_documented():
    d = build_demo(case_id=CASES[0].id)
    assert len(d["engine"]["pipeline"]) >= 5
    assert any("Adjunto IV" in p for p in d["engine"]["pipeline"])
    assert any("CP-SAT" in p for p in d["engine"]["pipeline"])
