"""Veredicto didáctico por caso + outcome opcional de Laura (números reales)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from flowiq_core.l17_demo import build_demo, list_cases


@pytest.mark.parametrize("case", list_cases())
def test_each_case_has_didactic_verdict_from_real_passes(case):
    d = build_demo(case["message"], case_id=case["id"])
    v = d["verdict"]
    assert v["recommended"] in ("A_historico", "B_sistema")
    assert v["recommended"] == d["recommended_option_id"]
    assert len(v["in_criollo"]) >= 4
    n = v["numbers"]
    assert n["noop_usd"] > 0
    assert n["historical_usd"] > 0
    assert n["system_usd"] > 0
    assert n["solver_calls_b"] > 0
    # Coherencia con opciones
    if v["propose_b"]:
        assert d["options"]["system"]["show"] is True
        assert n["system_usd"] < n["historical_usd"]
    else:
        assert d["options"]["system"].get("abstain") is True
        assert n["system_usd"] >= n["historical_usd"] - 1e-6


def test_outcome_endpoint_persists_optional_feedback():
    client = TestClient(app)
    r = client.post(
        "/api/l17/outcome",
        json={
            "case_id": "c1_pad_no_liberado",
            "chosen_option": "B_sistema",
            "what_done": "Apliqué B y reordené ETA",
            "result_note": "Set no paró; wait menor",
            "observed_cost_usd": 800000,
            "beat_historical": True,
            "persist": True,
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["persisted"] is True
    assert body["id"]
    assert body["optional"] is True
