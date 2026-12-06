"""Tool Execution Gateway — el LLM no ejecuta nada sin validación del servidor."""

from __future__ import annotations

import math
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable

from flowiq_core.llm_tools import ALLOWED_TOOLS, FORBIDDEN, ToolCall, ToolRegistry, parse_strategy_text


@dataclass
class ToolResult:
    status: str
    request_id: str
    tool_name: str
    tool_version: str = "v3-final"
    data: Any = None
    evidence_refs: list[str] = field(default_factory=list)
    units: dict[str, str] = field(default_factory=dict)
    assumptions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    execution_time_ms: float = 0.0
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "request_id": self.request_id,
            "tool_name": self.tool_name,
            "tool_version": self.tool_version,
            "data": self.data,
            "evidence_refs": self.evidence_refs,
            "units": self.units,
            "assumptions": self.assumptions,
            "warnings": self.warnings,
            "limitations": self.limitations,
            "missing_fields": self.missing_fields,
            "execution_time_ms": self.execution_time_ms,
            "error": self.error,
        }


READ_ONLY = {
    "get_source_status",
    "get_operational_context",
    "get_observed_deviations",
    "get_opportunity_details",
    "search_experiences",
    "check_applicability",
    "get_missing_information",
    "get_validation_result",
    "explain_score",
    "evaluate_alternative",
    "propose_model_change",
    "list_domain_capabilities",
    "get_capability_details",
    "explain_strategy_limitations",
}
DRAFT_ONLY = {
    "propose_observation",
    "prepare_experience",
    "parse_human_strategy",
    "compile_strategy_proposal",
    "validate_strategy_proposal",
}
COMPUTE = {"evaluate_alternative", "compare_strategy_set", "evaluate_strategy"}
READ_ONLY |= {"get_operational_model", "preview_model_changes", "anticipate_operational_risks"}


def _finite_numbers(obj: Any, path: str = "") -> list[str]:
    errs: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            errs.extend(_finite_numbers(v, f"{path}.{k}" if path else k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            errs.extend(_finite_numbers(v, f"{path}[{i}]"))
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            errs.append(f"non_finite:{path}")
    return errs


class ToolGateway:
    def __init__(self, registry: ToolRegistry, *, max_calls: int = 8):
        self.registry = registry
        self.max_calls = max_calls
        self.calls = 0
        self.audit: list[dict] = []

    def execute(self, name: str, arguments: dict | None = None, *, permission: str = "read_sources") -> ToolResult:
        rid = str(uuid.uuid4())
        t0 = time.perf_counter()
        arguments = arguments or {}
        if self.calls >= self.max_calls:
            return ToolResult(status="FAILED", request_id=rid, tool_name=name, error="tool_budget_exceeded")
        if name in FORBIDDEN or name not in ALLOWED_TOOLS:
            self.audit.append({"request_id": rid, "tool": name, "blocked": "forbidden_or_unknown"})
            return ToolResult(status="ACCESS_DENIED", request_id=rid, tool_name=name, error="tool_not_allowed")

        # validación semántica mínima de propuestas
        if name == "parse_human_strategy":
            text = arguments.get("hypothesis_text") or arguments.get("text") or ""
            parsed = parse_strategy_text(text)
            self.calls += 1
            ms = (time.perf_counter() - t0) * 1000
            tr = ToolResult(
                status="OK",
                request_id=rid,
                tool_name=name,
                data=parsed,
                assumptions=["Interpretación sujeta a confirmación humana"],
                execution_time_ms=ms,
            )
            self.audit.append(tr.to_dict())
            return tr

        raw = self.registry.run(ToolCall(name=name, arguments=arguments))
        self.calls += 1
        ms = (time.perf_counter() - t0) * 1000
        if not raw.get("ok"):
            tr = ToolResult(
                status="FAILED",
                request_id=rid,
                tool_name=name,
                error=str(raw.get("error")),
                execution_time_ms=ms,
            )
            self.audit.append(tr.to_dict())
            return tr

        data = raw.get("result")
        bad = _finite_numbers(data)
        warnings = []
        if bad:
            warnings.append(f"non_finite_fields:{bad}")
        # economía: forzar horizonte prospectivo en evaluate
        if name == "evaluate_alternative" and isinstance(data, dict):
            econ = data.get("economics") or {}
            if econ.get("replay_mode") and "retrospective" in str(econ.get("replay_mode")):
                return ToolResult(
                    status="FAILED",
                    request_id=rid,
                    tool_name=name,
                    error="retrospective_blocked_as_claim",
                    warnings=["No se permite devolver retrospectivo como evaluación vigente"],
                    execution_time_ms=ms,
                )
            data = {
                **data,
                "evaluation_horizon": econ.get("replay_mode") or "prospective_belief_change_at",
                "claim_policy": "prospectivo_vigente",
            }
            warnings.append("ASSUMPTION de tarifas de laboratorio")

        status = "OK"
        if data in (None, {}, []):
            status = "NO_DATA"
        tr = ToolResult(
            status=status,
            request_id=rid,
            tool_name=name,
            data=data,
            warnings=warnings,
            assumptions=["VALIDATED_EXPERIMENTAL / SIMULATED según fuente"],
            execution_time_ms=ms,
            evidence_refs=[f"tool:{name}"],
        )
        self.audit.append(tr.to_dict())
        return tr
