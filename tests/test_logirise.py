"""LogiRise knowledge loop — problema validado, datasets sim, aviso D-1."""

import pytest

from flowiq_core.logirise import (
    EXAMPLE_PROBLEM,
    PRODUCT,
    adjunto_iv_real,
    ai_proposal,
    build_flow,
    early_warning,
    list_datasets,
)


def test_product_name_and_problem():
    assert PRODUCT["name"] == "KnowRise"
    assert "collective" in PRODUCT["tagline"].lower()
    assert "reemplace" in PRODUCT["pitch"].lower()
    assert len(PRODUCT["solves"]) >= 4
    assert EXAMPLE_PROBLEM["status"] == "validated"
    assert EXAMPLE_PROBLEM["id"] == "L13-FLOWBACK-REUSE"
    assert EXAMPLE_PROBLEM.get("challenge") == "L13"


def test_datasets_include_simulated_waze_weather_maps():
    ds = list_datasets()
    kinds = {d["kind"] for d in ds}
    assert {"weather", "waze", "maps", "water"}.issubset(kinds)
    assert ds[0]["id"] == "l13_water_reuse"
    sims = [d for d in ds if d["kind"] in {"weather", "waze", "maps"}]
    assert all(d["source"] == "SIMULATED" and d["live"] is False for d in sims)


def test_adjunto_iv_real_public_detail():
    a = adjunto_iv_real()
    assert a["source"] == "REAL_PUBLIC"
    assert a["n_calibration"] == 2871
    assert a["metrics_used_in_engine"]["sand_per_stage_t_p50"] == pytest.approx(232.29, abs=0.01)
    assert "datos.energia.gob.ar" in (a.get("download_url") or "")
    assert a["file_exists"] is True
    adj = next(d for d in list_datasets() if d["id"] == "adjunto_iv")
    assert adj["source"] == "REAL_PUBLIC"
    assert adj["metrics_used_in_engine"]["sand_per_stage_t_p50"] > 200


def test_early_warning_d1_active_with_high_wind():
    w = early_warning()
    assert w["lead"] == "D-1"
    assert w["lead_hours"] == 24
    assert w["active"] is True
    assert w["fracture_stop_risk"] == "none"
    assert w["similar_history"] is not None


def test_collaborative_hides_internal_history():
    internal = build_flow(collaborative=False)
    collab = build_flow(collaborative=True)
    n_int = len(internal["steps"][2]["payload"]["items"])
    n_col = len(collab["steps"][2]["payload"]["items"])
    assert n_int > n_col
    assert all(i.get("shareable") for i in collab["steps"][2]["payload"]["items"])


def test_proposal_saves_sand_without_stop_risk():
    p = ai_proposal(collaborative=True)
    assert p["expected"]["sand_t_avoided_overbuy"] > 0
    assert p["expected"]["fracture_stop_risk"] == 0
    assert p["constraint_ok"] is True


def test_record_outcome():
    f = build_flow(collaborative=False, record=True, chosen_action="PROP-D1-NO-OVERBUY")
    assert f["outcome"] is not None
    assert f["outcome"]["result"]["fracture_stopped"] is False
    assert f["kpi"]["fracture_stop_risk"] == 0
