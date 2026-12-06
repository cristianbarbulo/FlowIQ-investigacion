from simulation.world import OperationalBelief
from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.optimizer_bridge import compare_solver_effect


def test_ortools_invoked_for_extended_strategy():
    base = OperationalBelief(unload_h=0.5)
    c = compile_strategy(
        "Escalonar llegadas, una sola posición en cambio de turno y stock preventivo"
    )
    assert c["belief_obj"] is not None
    bridge = compare_solver_effect(base, c["belief_obj"], seed=2, mechanism="crew_change")
    assert bridge["solver_invoked"] is True
    assert bridge["full_sim_after"]["solver_calls"] > 0
    assert bridge["full_sim_after"]["policy"] == "policy_ortools"


def test_deficits_respond_to_inventory_buffer():
    from flowiq_core.engine.optimizer_bridge import solve_for_belief

    a = solve_for_belief(OperationalBelief(unload_h=0.5))
    b = solve_for_belief(OperationalBelief(unload_h=0.5, inventory_safety_stages=1.0))
    assert sum(b["deficits_t"]) >= sum(a["deficits_t"]) - 1e-6
