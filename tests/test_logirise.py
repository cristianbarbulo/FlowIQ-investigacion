"""KnowRise knowledge loop — L13 agua (sin Waze/Maps/arena)."""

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


def test_datasets_are_l13_only():
    ds = list_datasets()
    ids = {d["id"] for d in ds}
    kinds = {d["kind"] for d in ds}
    assert "l13_water_reuse" in ids
    assert "adjunto_iv" in ids
    assert ds[0]["id"] == "l13_water_reuse"
    assert "water" in kinds
    assert "waze" not in kinds
    assert "maps" not in kinds
    assert "weather" not in kinds
    assert not any("waze" in d["id"] or "maps" in d["id"] or "weather" in d["id"] for d in ds)


def test_adjunto_iv_real_public_detail():
    a = adjunto_iv_real()
    assert a["source"] == "REAL_PUBLIC"
    assert a["n_calibration"] == 2871
    assert a["metrics_used_in_engine"]["sand_per_stage_t_p50"] == pytest.approx(232.29, abs=0.01)
    assert a["metrics_used_in_engine"]["engine_field"] == "agua_inyectada_m3"
    assert "datos.energia.gob.ar" in (a.get("download_url") or "")
    assert a["file_exists"] is True


def test_early_warning_is_pilot_regulation():
    w = early_warning()
    assert w["active"] is True
    assert w["fracture_stop_risk"] == "none"
    assert "10" in w["title"] or "10" in w["message"]
    assert w["signal"]["pilot_reuse_min_pct"] == 10
    assert "wind" not in (w.get("signal") or {})


def test_collaborative_hides_internal_history():
    internal = build_flow(collaborative=False)
    collab = build_flow(collaborative=True)
    n_int = len(internal["steps"][2]["payload"]["items"])
    n_col = len(collab["steps"][2]["payload"]["items"])
    assert n_int > n_col
    assert all(i.get("shareable") for i in collab["steps"][2]["payload"]["items"])


def test_proposal_meets_pilot_reuse():
    p = ai_proposal(collaborative=True)
    assert p["expected"]["reuse_pct"] >= 10
    assert p["expected"]["meets_pilot_10pct"] is True
    assert p["expected"]["fracture_stop_risk"] == 0
    assert p["constraint_ok"] is True
    assert "waze" not in str(p["datasets_used"]).lower()


def test_record_outcome():
    f = build_flow(collaborative=False, record=True, chosen_action="PROP-L13-ASSIGN")
    assert f["outcome"] is not None
    assert f["outcome"]["result"]["fracture_stopped"] is False
    assert f["kpi"]["fracture_stop_risk"] == 0
    assert "waze" not in f["honesty"]
    assert "maps" not in f["honesty"]
    assert "weather" not in f["honesty"]
