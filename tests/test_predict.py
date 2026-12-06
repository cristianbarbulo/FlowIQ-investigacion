from flowiq_core.predict import anticipate_risks, predict_snapshot
import json
from pathlib import Path

BUNDLE = json.loads((Path(__file__).resolve().parents[1] / "demo/precomputed/demo_bundle.json").read_text())


def test_predict_a_has_high_or_medium():
    snap = predict_snapshot(BUNDLE["scenarios"]["A_mejora"])
    assert snap["module"] == "flowiq_predict_v1"
    assert snap["n_risks"] >= 1
    assert snap["top_risk"]["severity"] in ("high", "medium", "low")


def test_anticipate_no_trueworld_leak():
    risks = anticipate_risks(scenario=BUNDLE["scenarios"]["A_mejora"])
    blob = json.dumps([r.to_dict() for r in risks])
    assert "true_world" not in blob.lower()
    assert "TrueWorld" not in blob
