"""Representación tipada de estrategias — sin código arbitrario."""

from __future__ import annotations

import re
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
    clarifying_questions: list[str] = Field(default_factory=list)
    requires_confirmation: bool = True
    validation_status: str = "draft"
    interpretation_kind: str = "ok"  # ok | ambiguous | unsupported | inadmissible


def _ambiguous(text: str, questions: list[str], assumptions: list[str] | None = None) -> StrategyProposal:
    return StrategyProposal(
        name="propuesta_ambigua",
        human_rationale=text,
        ops=[],
        assumptions=assumptions
        or [
            "La propuesta no se mapeó de forma unívoca a operaciones tipadas.",
            "No se evalúa ni se fuerza «mantener modelo» hasta aclarar.",
        ],
        clarifying_questions=questions,
        validation_status="ambiguous",
        interpretation_kind="ambiguous",
        requires_confirmation=True,
    )


def _unsupported(text: str, detail: str) -> StrategyProposal:
    return StrategyProposal(
        name="no_soportada",
        human_rationale=text,
        ops=[],
        assumptions=[detail],
        clarifying_questions=[],
        validation_status="unsupported",
        interpretation_kind="unsupported",
        requires_confirmation=False,
    )


def parse_natural_strategy(text: str) -> StrategyProposal:
    """Heurística determinista ampliada — el LLM no ejecuta ops libres."""
    raw = text or ""
    t = raw.lower()
    ops: list[StrategyOp] = []
    assumptions: list[str] = []
    name_parts: list[str] = []
    clarifying: list[str] = []

    # Alcance explícitamente no soportado
    if any(
        k in t
        for k in (
            "logística de agua completa",
            "logistica de agua completa",
            "cuadrillas de fractura completa",
            "agua y cuadrilla de fractura",
            "erp comercial",
            "avanzar cargo live",
        )
    ):
        return _unsupported(
            raw,
            "Fuera del alcance del Engineering Engine actual (agua/fractura integral u OT live).",
        )

    # Minutos → unload
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*min", t)
    if m or "cuarenta y cinco" in t:
        mins = float(m.group(1).replace(",", ".")) if m else 45.0
        hours = round(mins / 60.0, 4)
        if any(k in t for k in ("noche", "nocturn", "night", "turno noct")):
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
            name_parts.append("tiempo de descarga")

    # Escalonamiento / congestión de cola
    if any(
        k in t
        for k in (
            "escalon",
            "espaciar",
            "no acumular",
            "separar llegada",
            "separar las llegada",
            "stagger",
            "se me juntan",
            "se juntan",
            "boca de pozo",
            "evitar cola",
        )
    ):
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

    if any(k in t for k in ("congest", "camiones acumul", "cola en pad")):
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

    # Capacidad / posiciones
    one_pos = any(
        k in t
        for k in (
            "una posición",
            "1 posición",
            "sola posición",
            "una sola posición",
            "reducir a una posición",
            "menos personal",
        )
    )
    crew_change = any(k in t for k in ("cambio de turno", "cambio de cuadrilla", "relevo"))
    afternoon = any(k in t for k in ("tarde", "afternoon", "vespertin"))
    night = any(k in t for k in ("noche", "nocturn"))

    triple_word = bool(re.search(r"\b(triple|triplic|tres posiciones|3 posiciones|3 posic)\b", t))
    # «descarga triple» sin «posición» es ambiguo
    descarga_triple_vague = bool(re.search(r"descarga\s+triple", t)) and "posicion" not in t and "posición" not in t

    if one_pos or (crew_change and ("posicion" in t or "posición" in t or "capacidad" in t)):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_AVAILABILITY_WINDOW,
                parameter="crew_capacity_window",
                window_start_h=24.0,
                window_end_h=28.0,
                positions=1,
                rationale="Una posición durante cambio de turno/cuadrilla (ventana lab 24–28 h)",
            )
        )
        name_parts.append("capacidad cuadrilla")
        assumptions.append("Ventana de cambio de turno asumida 24–28 h si no está digitalizada.")
    elif triple_word and ("posicion" in t or "posición" in t or "bahía" in t or "bahia" in t):
        start, end = (14.0, 20.0) if afternoon else (24.0, 28.0)
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_AVAILABILITY_WINDOW,
                parameter="crew_capacity_window",
                window_start_h=start,
                window_end_h=end,
                positions=3,
                rationale="Tres posiciones en ventana temporal indicada",
            )
        )
        name_parts.append("capacidad ×3")
        if afternoon:
            assumptions.append("«Tarde» mapeada a ventana 14–20 h de horizonte de laboratorio.")
    elif descarga_triple_vague:
        clarifying.extend(
            [
                "¿«Descarga triple» significa tres posiciones/bahías de descarga simultáneas?",
                "¿O triplicar el tiempo de descarga por camión?",
                "¿La ventana «a la tarde» es 14–20 h del horizonte, u otro intervalo?",
            ]
        )

    # Inventario preventivo
    if any(
        k in t
        for k in (
            "stock preventivo",
            "inventario preventivo",
            "aumentar el stock",
            "aumentar stock",
            "no se quede sin arena",
            "buffer de arena",
        )
    ):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_INVENTORY_POLICY,
                parameter="inventory_safety_stages",
                value=1.0 if "aument" in t else 0.5,
                unit="stages",
                rationale="Buffer preventivo de inventario",
            )
        )
        name_parts.append("inventario preventivo")

    # Continuidad + límite económico → objetivo, no op física
    if "continuidad" in t or "priorizar continuidad" in t:
        name_parts.append("objetivo continuidad")
        assumptions.append("Objetivo soft: continuidad. No altera restricciones duras.")
    if any(k in t for k in ("límite económico", "limite economico", "tope de costo", "presupuesto")):
        assumptions.append("Límite económico declarado como preferencia; no es restricción dura del solver.")
        clarifying.append("¿Cuál es el tope económico en USD que no querés superar?")

    # Frases viejas de unload noche genéricas
    if not ops and any(k in t for k in ("más lenta de noche", "mas lenta de noche", "descarga lenta nocturna")):
        ops.append(
            StrategyOp(
                op=StrategyOpType.SET_CONDITIONAL_PARAMETER,
                parameter="unload_night_h",
                value=1.2,
                unit="h",
                rationale="Descarga nocturna más lenta (hipótesis lab)",
            )
        )
        name_parts.append("descarga nocturna")

    if any(k in t for k in ("mantener", "no cambiar", "abstener", "dejar como está", "dejar como esta")):
        if not ops:
            ops.append(StrategyOp(op=StrategyOpType.KEEP_CURRENT_MODEL, rationale="Abstención explícita"))
            name_parts.append("mantener modelo")

    # Ambiguo: hubo señales pero no ops
    if clarifying and not ops:
        return _ambiguous(raw, clarifying, assumptions)

    if not ops:
        # Señales parciales sin mapa → conversación, no keep model automático
        if any(k in t for k in ("probar", "propon", "quiero", "considerar", "evaluar", "estrateg")):
            return _ambiguous(
                raw,
                [
                    "¿Qué recurso querés modificar: posiciones de descarga, tiempos, llegadas, inventario o cuadrilla?",
                    "¿Hay una ventana horaria (cambio de turno, tarde, noche)?",
                    "¿El objetivo principal es continuidad, costo o un balance?",
                ],
                assumptions,
            )
        return _ambiguous(
            raw,
            [
                "No pude mapear la frase a una operación tipada. ¿Podés reformular con recurso + acción + momento?",
            ],
            assumptions,
        )

    objective: Literal["continuity", "cost", "compliance", "balanced"] = "balanced"
    if "continuidad" in t or "interrupc" in t:
        objective = "continuity"
    if any(k in t for k in ("costo", "barat", "económic", "economic")):
        objective = "cost"

    # Inadmisible físico: posiciones 0
    for op in ops:
        if op.op == StrategyOpType.SET_AVAILABILITY_WINDOW and op.positions is not None and int(op.positions) < 1:
            return StrategyProposal(
                name="inadmisible",
                human_rationale=raw,
                ops=ops,
                assumptions=["Posiciones < 1 viola restricción física de recepción."],
                validation_status="inadmissible",
                interpretation_kind="inadmissible",
            )

    status = "parsed"
    kind = "ok"
    if clarifying:
        status = "needs_clarification"
        kind = "ambiguous"

    return StrategyProposal(
        name=" + ".join(name_parts) or "estrategia",
        human_rationale=raw,
        ops=ops,
        assumptions=assumptions,
        clarifying_questions=clarifying,
        objective=objective,
        validation_status=status,
        interpretation_kind=kind,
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
        "clarifying_questions": p.clarifying_questions,
        "requires_confirmation": p.requires_confirmation,
        "validation_status": p.validation_status,
        "interpretation_kind": p.interpretation_kind,
        "human_rationale": p.human_rationale,
    }
