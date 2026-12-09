"""L13 water reuse — piloto ≥10%, asignaciones, registro."""

from __future__ import annotations

from flowiq_core.l13_water import (
    build_demo,
    list_cases,
    propose_assignments,
    register_decision,
)


def test_propose_meets_pilot_and_has_reuse():
    plan = propose_assignments()
    assert plan["kpi"]["available_m3"] > 0
    assert plan["kpi"]["reused_m3"] > 0
    assert plan["kpi"]["meets_pilot_10pct"] is True
    assert plan["kpi"]["reuse_pct"] >= 10
    assert any(a["to_type"] == "reuse_pad" for a in plan["assignments"])
    assert any(a["to_type"] == "disposal" for a in plan["assignments"])


def test_cases_and_demo_shape():
    cases = list_cases()
    assert len(cases) == 5
    d = build_demo("c1_balance_10")
    assert d["product"]["challenge"] == "L13"
    assert d["persona"]["name"] == "Mariano"
    assert d["kpi"]["meets_pilot_10pct"] is True
    assert len(d["plan_view"]["assignments"]) >= 1


def test_register_traceability():
    d = build_demo("c5_register_only")
    out = register_decision(
        case_id="c5_register_only",
        accepted=True,
        assignments=d["plan_view"]["assignments"][:2],
        operator_note="Acepto plan demo L13",
    )
    assert out["persisted"] is True
    assert out["id"]
    assert "trazabilidad" in out["ficha"]["titulo"].lower() or "Ficha" in out["ficha"]["titulo"]
