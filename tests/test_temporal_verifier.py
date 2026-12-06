from __future__ import annotations

from experiments.scenarios_v2 import scenario
from flowiq_core.verifier import verify_metrics
from simulation.model_v2 import SandLogisticsSimV2, default_plan, policy_ortools
from simulation.world import OperationalBelief


def test_pending_penalty_units_are_hours_based():
    # 1 etapa pendiente = 3 h × 8000 USD/h = 24000 — sin toneladas
    from simulation.model_v2 import Costs

    assert abs(Costs().pending_stage_usd - 24_000.0) < 1e-6


def test_prospective_intervention_tracks_post_diag_cost():
    sc = scenario(16)  # adequate fixed
    b0 = OperationalBelief(unload_h=0.5)
    b1 = OperationalBelief(unload_h=0.9)
    m0 = SandLogisticsSimV2(
        sc["cfg"], default_plan(12), b0, sc["true_world"], sc["disruptions"], seed=1, policy=policy_ortools,
        belief_change_at=(36.0, b0),
    ).run()
    m1 = SandLogisticsSimV2(
        sc["cfg"], default_plan(12), b0, sc["true_world"], sc["disruptions"], seed=1, policy=policy_ortools,
        belief_change_at=(36.0, b1),
    ).run()
    assert m0.t_intervention == 36.0
    assert m1.t_intervention == 36.0
    assert m0.cost_after_intervention_usd >= 0
    assert m1.cost_after_intervention_usd >= 0
    # el verificador recalcula costos aunque marque otras violaciones del escenario
    v = verify_metrics(
        {
            "inadmissible": 0,
            "mass_error_t": 0.0,
            "set_idle_h": m0.set_idle_h,
            "truck_wait_h": m0.truck_wait_h,
            "truck_km": m0.truck_km,
            "cost_usd": m0.cost_usd,
            "stages_pending": m0.stages_pending,
            "pending_penalty_usd": m0.pending_penalty_usd,
            "cost_with_pending_usd": m0.cost_with_pending_usd,
        }
    )
    assert v.checks["cost_recompute"] is True
    assert abs((v.recomputed_cost_usd or 0) - m0.cost_usd) <= 1.0


def test_tms_mock_dedup():
    from adapters.tms_mock import TmsEvent, TmsMockAdapter
    from pathlib import Path
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.jsonl"
        a = TmsMockAdapter(p)
        e = TmsEvent(event_id="x1", event_type="truck_arrived", occurred_at=1.0, available_at=1.0)
        assert a.ingest(e)["status"] == "accepted"
        assert a.ingest(e)["status"] == "duplicate_skipped"
