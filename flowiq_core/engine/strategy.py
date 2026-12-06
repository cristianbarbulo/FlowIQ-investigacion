"""Representación tipada de estrategias — sin código arbitrario."""

from __future__ import annotations

from enum import Enum
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrategyOpType(str, Enum):
    SET_PARAMETER = "SET_PARAMETER"
    SET_CONDITIONAL_PARAMETER = "SET_CONDITIONAL_PARAMETER"
    SET_RESOURCE_CAPACITY = "SET_RESOURCE_CAPACITY"
    SET_AVAILABILITY_WINDOW = "SET_AVAILABILITY_WINDOW"
    SET_INVENTORY_POLICY = "SET_INVENTORY_POLICY"
    SET_DISPATCH_POLICY = "SET_DISPATCH_POLICY"
    KEEP_CURRENT_MODEL = "KEEP_CURRENT_MODEL"


ALLOWED_PARAMS = {
    "unload_h",
    "unload_night_h",
    "discharge_positions",
    "congestion_per_truck_h",
    "stagger_min_gap_h",
    "inventory_safety_stages",
}

HARD_CONSTRAINT_FIELDS = {
    "forbid_negative_inventory",
    "forbid_overfill_pad",
    "max_inadmissible",
}


class StrategyOp(BaseModel):
    model_config = ConfigDict(extra="forbid")

    op: StrategyOpType
    parameter: str | None = None
    value: float | int | None = None
    unit: str | None = None
    window_start_h: float | None = None
    window_end_h: float | None = None
    positions: int | None = None
    rationale: str = ""

    @field_validator("parameter")
    @classmethod
    def _param_ok(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v in HARD_CONSTRAINT_FIELDS:
            raise ValueError(f"hard_constraint_not_modifiable:{v}")
        if v not in ALLOWED_PARAMS and v not in ("crew_capacity_window",):
            raise ValueError(f"unsupported_parameter:{v}")
        return v


class StrategyProposal(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proposal_id: str = Field(default_factory=lambda: str(uuid4()))
    name: str = "estrategia"
    scenario_id: str = "A_mejora"
    base_model_version: str = "v3-final"
    objective: Literal["continuity", "cost", "compliance", "balanced"] = "balanced"
    human_rationale: str = ""
    ops: list[StrategyOp] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    requires_confirmation: bool = True
    validation_status: str = "draft"


def parse_natural_strategy(text: str) -> StrategyProposal:
    """Heurística determinista — el LLM no ejecuta ops libres."""
    t = (text or "").lower()
    ops: list[StrategyOp] = []
    assumptions: list[str] = []
    name_parts: list[str] = []

    # 45 minutos / números + noche
    import re

    m = re.search(r"(\d+(?:[.,]\d+)?)\s*min", t)
    if m or "cuarenta y cinco" in t:
        mins = float(m.group(1).replace(",", ".")) if m else 45.0
        hours = round(mins / 60.0, 4)
        if any(k in t for k in ("noche", "nocturn", "night", "turno")):
            ops.append(
                StrategyOp(
                    op=StrategyOpType.SET_CONDITIONAL_PARAMETER,
                    parameter="unload_night_h",
                    value=hours,
                    unit="h",
                    rationale=f"{mins} min → {hours} h nocturnos",
                )
            )
            name_parts.append("descarga nocturna")
        else:
            ops.append(
                StrategyOp(
                    op=StrategyOpType.SET_PARAMETER,
                    parameter="unload_h",
                    value=hours,
                    unit="h",
                    rationale=f"{mins} min → {hours} h",
                )
            )
            name_parts.append("unload")

    if any(k in t for k in ("escalon", "espaciar", "no acumular", "cola")):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_DISPATCH_POLICY,
                parameter="stagger_min_gap_h",
                value=0.25,
                unit="h",
                rationale="Escalonar llegadas (gap 15 min)",
            )
        )
        name_parts.append("escalonamiento")

    if any(k in t for k in ("una posición", "1 posición", "sola posición", "menos personal", "cambio de turno", "cambio de cuadrilla")):
        # ventana genérica de demo si no hay cifras
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_AVAILABILITY_WINDOW,
                parameter="crew_capacity_window",
                window_start_h=24.0,
                window_end_h=28.0,
                positions=1,
                rationale="Una posición durante cambio de turno (ventana lab 24–28 h)",
            )
        )
        name_parts.append("capacidad cuadrilla")
        assumptions.append("Ventana de cambio de turno asumida 24–28 h si no está digitalizada.")

    if any(k in t for k in ("stock preventivo", "inventario preventivo", "no se quede sin arena", "continuidad")):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_INVENTORY_POLICY,
                parameter="inventory_safety_stages",
                value=0.5,
                unit="stages",
                rationale="Buffer preventivo de media etapa",
            )
        )
        name_parts.append("inventario preventivo")

    if any(k in t for k in ("congest", "camiones acumul")):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_PARAMETER,
                parameter="congestion_per_truck_h",
                value=0.2,
                unit="h/truck",
                rationale="Creencia de demora por ocupación",
            )
        )
        name_parts.append("congestión")

    if not ops:
        if any(k in t for k in ("mantener", "no cambiar", "abst")):
            ops.append(StrategyOp(op=StrategyOpType.KEEP_CURRENT_MODEL, rationale="Abstención"))
            name_parts.append("mantener modelo")
        else:
            return StrategyProposal(
                name="propuesta_ambigua",
                human_rationale=text,
                ops=[],
                assumptions=["No se pudo mapear a operaciones soportadas"],
                validation_status="unsupported_or_ambiguous",
            )

    objective = "continuity" if "continuidad" in t or "interrupc" in t else "balanced"
    if "costo" in t or "barat" in t:
        objective = "cost"

    return StrategyProposal(
        name=" + ".join(name_parts) or "estrategia",
        human_rationale=text,
        ops=ops,
        assumptions=assumptions,
        objective=objective,  # type: ignore[arg-type]
        validation_status="parsed",
    )


def strategy_to_preview(p: StrategyProposal) -> dict[str, Any]:
    return {
        "proposal_id": p.proposal_id,
        "title": f"Estrategia propuesta: {p.name}",
        "objective": p.objective,
        "changes": [
            {
                "op": o.op.value,
                "parameter": o.parameter,
                "value": o.value,
                "unit": o.unit,
                "window": [o.window_start_h, o.window_end_h, o.positions]
                if o.op == StrategyOpType.SET_AVAILABILITY_WINDOW
                else None,
                "rationale": o.rationale,
            }
            for o in p.ops
        ],
        "assumptions": p.assumptions,
        "requires_confirmation": p.requires_confirmation,
        "validation_status": p.validation_status,
        "human_rationale": p.human_rationale,
    }
