"""Compilador de propuestas → belief evaluable + vista previa."""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from dataclasses import asdict, fields
from typing import Any

from flowiq_core.engine.registry import get_capability
from flowiq_core.engine.strategy import (
    ALLOWED_PARAMS,
    StrategyOp,
    StrategyOpType,
    StrategyProposal,
    parse_natural_strategy,
    strategy_to_preview,
)
from simulation.world import OperationalBelief


class CompileError(Exception):
    def __init__(self, code: str, detail: str = ""):
        self.code = code
        self.detail = detail
        super().__init__(f"{code}:{detail}")


def _belief_dict(b: OperationalBelief) -> dict:
    return {f.name: getattr(b, f.name) for f in fields(b)}


def validate_strategy(proposal: StrategyProposal) -> dict[str, Any]:
    issues: list[str] = []
    unsupported: list[str] = []
    caps_used: list[str] = []

    if not proposal.ops:
        issues.append("empty_ops")
        if proposal.interpretation_kind == "unsupported":
            unsupported.append("explicitly_unsupported_scope")
        elif proposal.interpretation_kind == "ambiguous":
            issues.append("ambiguous_needs_clarification")
        else:
            unsupported.append("no_mappable_operations")

    for op in proposal.ops:
        if op.op == StrategyOpType.KEEP_CURRENT_MODEL:
            caps_used.append("unload_regime")
            continue
        if op.op in (StrategyOpType.SET_PARAMETER, StrategyOpType.SET_CONDITIONAL_PARAMETER):
            caps_used.append("unload_regime" if op.parameter in ("unload_h", "unload_night_h") else "congestion_queues")
            if op.parameter not in ALLOWED_PARAMS:
                issues.append(f"bad_param:{op.parameter}")
            if op.value is None or (isinstance(op.value, float) and (op.value != op.value or abs(op.value) == float("inf"))):
                issues.append(f"non_finite:{op.parameter}")
            if op.parameter in ("unload_h", "unload_night_h") and op.value is not None:
                if not (0.1 <= float(op.value) <= 4.0):
                    issues.append(f"out_of_range:{op.parameter}")
            if op.parameter == "discharge_positions" and op.value is not None:
                if int(op.value) < 1 or int(op.value) > 6:
                    issues.append("out_of_range:discharge_positions")
        elif op.op == StrategyOpType.SET_AVAILABILITY_WINDOW:
            caps_used.append("crew_availability")
            cap = get_capability("crew_availability")
            if not cap or cap["status"] == "UNSUPPORTED":
                unsupported.append("crew_availability")
            if op.positions is None or op.window_start_h is None or op.window_end_h is None:
                issues.append("incomplete_crew_window")
            elif float(op.window_end_h) <= float(op.window_start_h):
                issues.append("invalid_window_order")
            elif int(op.positions) < 1:
                issues.append("positions_lt_1")
        elif op.op == StrategyOpType.SET_DISPATCH_POLICY:
            caps_used.append("congestion_queues")
        elif op.op == StrategyOpType.SET_INVENTORY_POLICY:
            caps_used.append("inventory_policy")
        else:
            issues.append(f"unknown_op:{op.op}")

    # water/fracture full
    low = (proposal.human_rationale or "").lower()
    if any(k in low for k in ("agua y cuadrilla", "logística de agua", "cuadrillas de fractura completa")):
        unsupported.append("water_crew_fracture_full")
        issues.append("partial_or_unsupported_scope")

    ok = not issues and not unsupported
    status = "OK" if ok else ("UNSUPPORTED" if unsupported and not proposal.ops else "INVALID")
    if proposal.interpretation_kind == "ambiguous" and not proposal.ops:
        status = "AMBIGUOUS"
        ok = False
    elif proposal.interpretation_kind == "inadmissible":
        status = "INADMISSIBLE"
        ok = False
    if unsupported and proposal.ops and not [i for i in issues if not i.startswith("partial")]:
        status = "PARTIAL"
        ok = False

    return {
        "ok": ok and status == "OK",
        "status": status,
        "issues": issues,
        "unsupported": unsupported,
        "capabilities_used": sorted(set(caps_used)),
        "clarifying_questions": list(proposal.clarifying_questions or []),
        "interpretation_kind": proposal.interpretation_kind,
        "preview": strategy_to_preview(proposal),
    }


def belief_from_ops(base: OperationalBelief, ops: list[StrategyOp]) -> OperationalBelief:
    d = _belief_dict(base)
    windows = list(d.get("crew_capacity_windows") or [])
    for op in ops:
        if op.op == StrategyOpType.KEEP_CURRENT_MODEL:
            continue
        if op.op in (StrategyOpType.SET_PARAMETER, StrategyOpType.SET_CONDITIONAL_PARAMETER, StrategyOpType.SET_DISPATCH_POLICY, StrategyOpType.SET_INVENTORY_POLICY):
            if op.parameter and op.parameter in ALLOWED_PARAMS and op.value is not None:
                if op.parameter == "discharge_positions":
                    d[op.parameter] = int(op.value)
                else:
                    d[op.parameter] = float(op.value)
        elif op.op == StrategyOpType.SET_AVAILABILITY_WINDOW:
            windows.append((float(op.window_start_h), float(op.window_end_h), int(op.positions or 1)))
            d["crew_capacity_windows"] = windows
    d["notes"] = (d.get("notes") or "") + "|engine_compiled"
    # solo campos conocidos por dataclass
    known = {f.name for f in fields(OperationalBelief)}
    return OperationalBelief(**{k: v for k, v in d.items() if k in known})


def compile_strategy(
    proposal: StrategyProposal | dict | str,
    *,
    base_belief: OperationalBelief | None = None,
) -> dict[str, Any]:
    if isinstance(proposal, str):
        proposal = parse_natural_strategy(proposal)
    elif isinstance(proposal, dict):
        proposal = StrategyProposal.model_validate(proposal)

    validation = validate_strategy(proposal)
    base = base_belief or OperationalBelief(unload_h=0.5)
    if validation["status"] in ("INVALID", "UNSUPPORTED") and not proposal.ops:
        return {
            "status": validation["status"],
            "validation": validation,
            "compiled_belief": None,
            "hash": None,
            "proposal": proposal.model_dump(),
            "preview": validation["preview"],
        }

    compiled = belief_from_ops(base, proposal.ops)
    # Hash estable: sin proposal_id (cada parseo genera UUID distinto)
    payload = {
        "ops": [o.model_dump(exclude_none=True) for o in proposal.ops],
        "belief": _belief_dict(compiled),
        "objective": proposal.objective,
        "human_rationale": proposal.human_rationale,
    }
    h = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()[:16]
    return {
        "status": "OK" if validation["status"] in ("OK", "PARTIAL") else validation["status"],
        "validation": validation,
        "compiled_belief": _belief_dict(compiled),
        "belief_obj": compiled,
        "hash": h,
        "proposal": proposal.model_dump(),
        "preview": validation["preview"],
        "partial": validation["status"] == "PARTIAL",
        "note": (
            "Evaluación parcial: solo se aplican ops representables."
            if validation["status"] == "PARTIAL"
            else "Copia inmutable compilada; no modifica el modelo original."
        ),
    }


def merge_strategies(a: StrategyProposal, b: StrategyProposal) -> StrategyProposal:
    """Combina ops; detecta conflicto simple mismo parámetro con valores distintos."""
    ops = list(a.ops) + list(b.ops)
    seen: dict[str, Any] = {}
    conflicts = []
    for o in ops:
        key = o.parameter or o.op.value
        if key in seen and seen[key] != o.value:
            conflicts.append(key)
        seen[key] = o.value
    return StrategyProposal(
        name=f"{a.name} + {b.name}",
        scenario_id=a.scenario_id,
        objective=a.objective,
        human_rationale=f"{a.human_rationale} | {b.human_rationale}",
        ops=ops,
        assumptions=list(a.assumptions) + list(b.assumptions) + ([f"conflict:{c}" for c in conflicts]),
        validation_status="composed",
    )
