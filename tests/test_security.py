from flowiq_core.experience import Experience
from flowiq_core.security import Org, SecurityGateway
from flowiq_core.experience import applicability


def test_private_isolation():
    gw = SecurityGateway()
    gw.register(Org("A", "A"))
    gw.register(Org("B", "B"))
    exp = Experience(
        id="1",
        org="A",
        problem_type="sand_disruption",
        context={"kind": "pause", "material": "sand"},
        missing_info=[],
        decision="rolling",
        policy="rolling",
        expected={},
        observed={"cost_usd": 1},
        constraints={},
        evidence_level="simulated",
        model_version="t",
    )
    gw.put_private("A", exp)
    try:
        gw.get_private("A", "B")
        assert False, "debía denegar"
    except PermissionError:
        pass


def test_block_sensitive_share():
    gw = SecurityGateway()
    gw.register(Org("A", "A"))
    exp = Experience(
        id="2",
        org="A",
        problem_type="sand_disruption",
        context={"kind": "pause", "material": "sand", "price": 10},
        missing_info=[],
        decision="rolling",
        policy="rolling",
        expected={},
        observed={},
        constraints={},
        evidence_level="simulated",
        model_version="t",
    )
    assert gw.share("A", exp) is None


def test_applicability_rejects_incompatible_material():
    exp = Experience(
        id="3",
        org="A",
        problem_type="sand_disruption",
        context={"material": "water", "duration_h": 4, "min_pad_storage_t": 0},
        missing_info=[],
        decision="rolling",
        policy="rolling",
        expected={},
        observed={"inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="t",
        tags=["incompatible"],
    )
    ok, why = applicability(exp, {"material": "sand", "duration_h": 4, "depot_stock_total": 1000, "min_stock_required": 10, "pad_storage_t": 400})
    assert not ok
