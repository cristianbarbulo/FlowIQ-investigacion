"""KnowRise knowledge loop — L13 con catálogo completo de fuentes."""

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


REQUIRED_SOURCE_IDS = {
    "adjunto_iv",
    "capitulo_iv_produccion",
    "registro_pozos_coords",
    "mapa_neuquen_instalaciones",
    "precio_gasoil_surtidor",
    "dolar_oficial_bcra",
    "osrm_routing",
    "disp_260_26",
}


def test_product_name_and_problem():
    assert PRODUCT["name"] == "KnowRise"
    assert EXAMPLE_PROBLEM["id"] == "L13-FLOWBACK-REUSE"
    assert EXAMPLE_PROBLEM.get("challenge") == "L13"


def test_datasets_catalog_complete():
    ds = list_datasets()
    ids = {d["id"] for d in ds}
    assert REQUIRED_SOURCE_IDS.issubset(ids)
    assert "waze" not in {d["kind"] for d in ds}
    assert "maps" not in {d["kind"] for d in ds}
    adj = next(d for d in ds if d["id"] == "adjunto_iv")
    assert adj["source"] == "REAL_PUBLIC"
    assert adj["metrics_used_in_engine"]["wells_2025_vm"] == 457
    assert adj["metrics_used_in_engine"]["agua_m3_median_2025"] == pytest.approx(77023.7, abs=1)
    assert any(d["id"] == "sim_calidad_agua" for d in ds)
    assert any(d["id"] == "osrm_routing" and d["source"] == "TOOL" for d in ds)


def test_adjunto_iv_real_public_detail():
    a = adjunto_iv_real()
    assert a["source"] == "REAL_PUBLIC"
    assert a["n_calibration"] == 2871
    assert a["file_exists"] is True


def test_early_warning_is_pilot_regulation():
    w = early_warning()
    assert w["active"] is True
    assert w["signal"]["canon_usd_per_m3_vigente"] == 4.5


def test_collaborative_hides_internal_history():
    internal = build_flow(collaborative=False)
    collab = build_flow(collaborative=True)
    assert len(internal["steps"][2]["payload"]["items"]) > len(collab["steps"][2]["payload"]["items"])


def test_proposal_meets_pilot_reuse():
    p = ai_proposal(collaborative=True)
    assert p["expected"]["reuse_pct"] >= 10
    assert p["expected"]["meets_pilot_10pct"] is True


def test_record_outcome():
    f = build_flow(collaborative=False, record=True, chosen_action="PROP-L13-ASSIGN")
    assert f["outcome"]["result"]["fracture_stopped"] is False
    assert "waze" not in f["honesty"]
