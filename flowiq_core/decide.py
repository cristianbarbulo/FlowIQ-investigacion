"""Motor de decisión FlowIQ L17: recupera, filtra aplicabilidad, elige política y reevalúa."""

from __future__ import annotations

from .experience import Experience, ExperienceMemory, applicability
from baselines.policies import policy_none, policy_rolling, policy_rules


POLICY_MAP = {
    "none": policy_none,
    "rules": policy_rules,
    "rolling": policy_rolling,
}


def choose_policy(
    memory: ExperienceMemory,
    current: dict,
    mode: str = "flowiq",
) -> tuple[str, list[str]]:
    """mode: none | rules | rolling | structured | flowiq"""
    if mode in POLICY_MAP:
        return mode, []

    hits = memory.search_structured(
        {
            "problem_type": "sand_disruption",
            "kind": current.get("kind"),
            "duration_h": current.get("duration_h"),
            "n_active_sets": current.get("n_active_sets"),
        },
        k=8,
    )
    reasons = []
    if mode == "structured":
        # D: toma la experiencia más similar sin filtro duro
        if not hits:
            return "rolling", ["no_memory_fallback_rolling"]
        best = hits[0]
        reasons.append(f"structured:{best.id}")
        return best.policy if best.policy in POLICY_MAP else "rolling", reasons

    # E: FlowIQ con filtro de aplicabilidad
    usable: list[Experience] = []
    for e in hits:
        ok, why = applicability(e, current)
        if ok:
            usable.append(e)
            reasons.append(f"accept:{e.id}")
        else:
            reasons.append(f"reject:{e.id}:{why}")
    if not usable:
        return "rolling", reasons + ["no_applicable_fallback_rolling"]
    # elegir la de menor costo observado entre aplicables
    best = min(usable, key=lambda e: float(e.observed.get("cost_usd", 1e18)))
    pol = best.policy if best.policy in POLICY_MAP else "rolling"
    reasons.append(f"selected:{best.id}:{pol}")
    return pol, reasons
