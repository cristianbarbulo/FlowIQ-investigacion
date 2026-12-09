"""L13 water reuse — hoy 3% → 10% → 15%, canon Neuquén."""

from __future__ import annotations

from flowiq_core.l13_water import (
    build_demo,
    list_cases,
    propose_assignments,
    register_decision,
)


def test_cases_only_3_10_15():
    cases = list_cases()
    assert [c["id"] for c in cases] == ["c_hoy_3", "c_pasar_10", "c_pasar_15"]
    assert [c["target_reuse_pct"] for c in cases] == [3, 10, 15]


def test_hoy_3_status_quo():
    plan = propose_assignments(target_reuse_pct=3.0, stop_at_target=True)
    assert 2.0 <= plan["kpi"]["reuse_pct"] <= 4.5
    assert plan["kpi"]["meets_pilot_10pct"] is False
    assert plan["cost_context"]["canon_usd_per_m3_vigente"] == 4.5
    assert plan["cost_context"]["canon_usd_per_m3_enero_2027"] == 5.41


def test_pasar_10_meets_pilot():
    plan = propose_assignments(target_reuse_pct=10.0, stop_at_target=True)
    assert plan["kpi"]["reuse_pct"] >= 9.5
    assert plan["kpi"]["meets_pilot_10pct"] is True
    assert plan["kpi"]["canon_saved_usd"] > 0
    assert "vs_hoy_3pct" in plan["kpi"]
    assert plan["kpi"]["vs_hoy_3pct"]["canon_saved_extra_usd"] >= 0


def test_pasar_15_more_than_10():
    p10 = propose_assignments(target_reuse_pct=10.0, stop_at_target=True)
    p15 = propose_assignments(target_reuse_pct=15.0, stop_at_target=True)
    assert p15["kpi"]["reuse_pct"] >= p10["kpi"]["reuse_pct"] - 0.2
    assert p15["kpi"]["reuse_pct"] >= 14.5
    assert p15["kpi"]["canon_saved_usd"] >= p10["kpi"]["canon_saved_usd"] - 1


def test_demo_and_register():
    d = build_demo("c_pasar_10")
    assert d["product"]["challenge"] == "L13"
    assert d["kpi"]["meets_pilot_10pct"] is True
    assert d["cost_context"]["canon_usd_per_m3_vigente"] == 4.5
    brief = d["proposal_brief"]
    assert brief["improvement"]["yes"] is True
    assert len(brief["flow_trail"]) == 4
    assert brief["result"]["reuse_pct"] >= 9.5
    assert brief["moves_reuse"]
    out = register_decision(
        case_id="c_pasar_10",
        accepted=True,
        assignments=d["plan_view"]["assignments"][:2],
        operator_note="Acepto plan 10%",
    )
    assert out["persisted"] is True


def test_hoy_3_no_improvement_flag():
    d = build_demo("c_hoy_3")
    assert d["proposal_brief"]["improvement"]["yes"] is False
    assert "status quo" in d["proposal_brief"]["improvement"]["label"].lower()


def test_pitch_lots_reuse_pays_far_goes_to_sump():
    plan = propose_assignments(target_reuse_pct=10.0, stop_at_target=True)
    reuse = [a for a in plan["assignments"] if a["to_type"] == "reuse_pad"]
    assert all(a["costs"]["net_saving_usd"] > 0 for a in reuse)
    ab = next(a for a in reuse if a["from_pad"] == "Pad A" and a["to"] == "Pad B")
    assert ab["distance_km"] == 8.0
    assert ab["blend_pct_on_demand"] == 20.0
    assert 4200 <= ab["costs"]["net_saving_usd"] <= 4600
    c = next(a for a in plan["assignments"] if a["from_pad"] == "Pad C")
    assert c["to_type"] == "disposal"
    assert c["reason"] == "flete_se_come_el_ahorro"
    assert c["rejected_reuse"]["distance_km"] >= 55
    assert c["rejected_reuse"]["net_saving_usd"] < 0
    assert plan["kpi"]["net_saving_usd"] > 0


def test_never_yes_with_negative_net_and_history_varies():
    hist = set()
    for case in list_cases():
        brief = build_demo(case["id"])["proposal_brief"]
        if brief["improvement"]["yes"]:
            assert brief["improvement"]["net_saving_usd"] > 0
        hist.add(brief["history"]["id"])
    assert len(hist) == 3
