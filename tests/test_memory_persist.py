"""Persistencia de memoria colectiva: guardar → 'reinicio' → recuperar."""

from __future__ import annotations

from pathlib import Path

from flowiq_core.experience import Experience, applicability
from flowiq_core.memory_store import CollectiveMemoryStore


def test_memory_survives_reconnect(tmp_path: Path):
    db = tmp_path / "mem.sqlite3"
    store = CollectiveMemoryStore(db)
    exp = Experience(
        id="persist_1",
        org="orgA",
        problem_type="unload_calibration",
        context={"kind": "shift_effect", "material": "sand", "duration_h": 0.7, "n_active_sets": 3, "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=0.5;unload_night_h=1.2",
        policy="update_unload",
        expected={},
        observed={"inadmissible": 0, "cost_usd": 1.0},
        constraints={},
        evidence_level="simulated",
        model_version="v3-final",
    )
    store.save_experience(exp, author_experimental="test")
    # nuevo handle = reinicio de proceso
    store2 = CollectiveMemoryStore(db)
    items = store2.to_memory_items()
    assert any(e.id == "persist_1" for e in items)
    ok, why = applicability(
        items[0],
        {"material": "sand", "duration_h": 0.7, "n_active_sets": 3, "depot_stock_total": 9, "min_stock_required": 1, "pad_storage_t": 400},
    )
    assert ok and why == "ok"
    # incompatible
    ok2, why2 = applicability(items[0], {"material": "water", "duration_h": 0.7, "n_active_sets": 3, "depot_stock_total": 9, "min_stock_required": 1, "pad_storage_t": 400})
    assert not ok2


def test_supersede_keeps_both_versions(tmp_path: Path):
    db = tmp_path / "mem2.sqlite3"
    store = CollectiveMemoryStore(db)
    old = Experience(
        id="old",
        org="orgA",
        problem_type="unload_calibration",
        context={"material": "sand", "kind": "shift_effect", "duration_h": 0.5, "n_active_sets": 3, "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=1.0",
        policy="update_unload",
        expected={},
        observed={"inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="v3-final",
    )
    store.save_experience(old)
    new = Experience(
        id="new",
        org="orgA",
        problem_type="unload_calibration",
        context={"material": "sand", "kind": "shift_effect", "duration_h": 0.5, "n_active_sets": 3, "min_pad_storage_t": 0},
        missing_info=[],
        decision="unload_h=0.5;unload_night_h=1.15",
        policy="update_unload",
        expected={},
        observed={"inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="v3-final",
    )
    store.supersede("old", new)
    active = store.list_active()
    assert len(active) == 1 and active[0]["id"] == "new"
    with store._conn() as c:
        row = c.execute("SELECT approval_status, superseded_by FROM experiences WHERE id='old'").fetchone()
    assert row["approval_status"] == "superseded"
    assert row["superseded_by"] == "new"
