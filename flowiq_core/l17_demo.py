"""Demo L17 — cambio de programa → impacto → opción histórica + opción sistema.

Reglas (hackathon / jurado):
- Consumo calibrado con Adjunto IV (REAL_PUBLIC → DERIVED).
- Programa del set, camiones y cuadrillas: SIMULATED (explícito).
- Costos USD/h: ASSUMPTION.
- Set parado CUESTA (nunca se cuenta como ahorro).
- Opción B solo si mejora vs plan actual y vs histórico A.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CALIB_PATH = ROOT / "data" / "calibration" / "vm_distributions_v3.json"

# ASSUMPTION — no tarifas contractuales
SET_IDLE_USD_PER_H = 8_000.0
TRUCK_WAIT_USD_PER_H = 120.0
CREW_WAIT_USD_PER_H = 450.0
IMPLEMENT_USD = 2_000.0

# REFERENCE / contexto evento
TRAVEL_H_PLANNED = 48.0
TRAVEL_H_OBSERVED = 72.0  # banda 70–75
TRUCK_CAPACITY_T = 36.0


@dataclass(frozen=True)
class Provenance:
    label: str
    classification: str  # REAL_PUBLIC | DERIVED | REFERENCE | ASSUMPTION | SIMULATED
    source: str


def _calib() -> dict[str, Any]:
    return json.loads(CALIB_PATH.read_text(encoding="utf-8"))


def arena_p50_t() -> float:
    return float(_calib()["arena_tn_per_stage"]["p50"])


def stages_per_day_assumption() -> float:
    """~9 etapas/día productivas — ASSUMPTION alineada a IAPG/contexto evento, no del Adjunto IV horario."""
    return 9.0


def parse_program_change(text: str) -> dict[str, Any]:
    """Parser determinista (sin LLM). Fallback del aviso WhatsApp."""
    t = (text or "").lower()
    shift_h = 14.0
    set_id = "3"
    pad = "PAD B"
    if "+14" in t or "14 h" in t or "jueves" in t or "no está liberado" in t or "no esta liberado" in t:
        shift_h = 14.0
    if "set 3" in t or "set3" in t:
        set_id = "3"
    if "pad c" in t:
        pad = "PAD C"
    elif "pad b" in t:
        pad = "PAD B"
    return {
        "set_id": set_id,
        "pad": pad,
        "shift_h": shift_h,
        "raw": text,
        "parser": "deterministic_rules",
        "llm": False,
    }


def _impact(shift_h: float) -> dict[str, Any]:
    """Impacto SIMULATED del corrimiento de ventana (caso demo fijo reproducible)."""
    trucks_early = 9
    trucks_divert = 4
    trucks_hold = 5
    crew_early_h = shift_h
    # Esperas si no se actúa: camiones llegan a ventana vieja y esperan el corrimiento
    truck_wait_h = trucks_early * shift_h
    crew_wait_h = crew_early_h
    set_idle_h = 0.0  # el set aún no arrancó; el costo es espera de recursos + riesgo de cola
    # Costo de NO actuar: recursos esperando la nueva ventana
    cost_do_nothing = (
        truck_wait_h * TRUCK_WAIT_USD_PER_H
        + crew_wait_h * CREW_WAIT_USD_PER_H
        + shift_h * SET_IDLE_USD_PER_H * 0.25  # fracción de riesgo de set (ASSUMPTION)
    )
    return {
        "trucks_out_of_window": trucks_early,
        "trucks_hold": trucks_hold,
        "trucks_divert": trucks_divert,
        "crew_early_h": crew_early_h,
        "truck_wait_h_if_noop": truck_wait_h,
        "crew_wait_h_if_noop": crew_wait_h,
        "set_idle_risk_h": shift_h * 0.25,
        "cost_do_nothing_usd": round(cost_do_nothing, 2),
        "lanes": [
            {
                "id": "set",
                "label": f"Set 3 · PAD B",
                "old_window": "ventana vieja",
                "new_window": f"ventana nueva (+{shift_h:.0f} h)",
                "status": "shifted",
            },
            {
                "id": "sand",
                "label": "Arena en ruta",
                "problem": f"{trucks_early} camiones llegan antes",
                "status": "red",
            },
            {
                "id": "crew",
                "label": "Cuadrilla wireline",
                "problem": f"llega {crew_early_h:.0f} h antes",
                "status": "red",
            },
        ],
    }


def _historical_option(shift_h: float, noop_cost: float) -> dict[str, Any]:
    """Mejor histórico: patrón de casos similares (memoria de laboratorio / política conocida)."""
    # Política histórica observada en lab: frenar mayoría en acopio, desviar minoría, mover turno
    hold = 5
    divert = 4
    truck_wait = hold * 4.0 + divert * 1.5  # menos espera que noop
    crew_wait = 2.0  # turno B
    set_risk = shift_h * 0.10
    cost = (
        truck_wait * TRUCK_WAIT_USD_PER_H
        + crew_wait * CREW_WAIT_USD_PER_H
        + set_risk * SET_IDLE_USD_PER_H
        + IMPLEMENT_USD
    )
    return {
        "id": "A_historico",
        "title": "Mejor histórico",
        "summary": "En cambios +12–16 h, frenar en acopio + desviar a PAD vecino + turno B de wireline.",
        "actions": [
            f"Frenar {hold} camiones en acopio hasta nueva ventana",
            f"Desviar {divert} camiones a PAD C",
            "Mover cuadrilla wireline a turno B",
        ],
        "metrics": {
            "trucks_out_of_window_after": 1,
            "truck_wait_h": truck_wait,
            "crew_wait_h": crew_wait,
            "set_idle_risk_h": set_risk,
            "cost_usd": round(cost, 2),
            "saving_vs_noop_usd": round(noop_cost - cost, 2),
        },
        "provenance": asdict(
            Provenance(
                "Memoria de casos similares (laboratorio)",
                "SIMULATED",
                "flowiq_core/l17_demo.py::_historical_option",
            )
        ),
        "show": True,
    }


def _system_option(shift_h: float, noop_cost: float, hist_cost: float) -> dict[str, Any]:
    """Opción del sistema: reoptimiza hold/divert. Solo se muestra si mejora."""
    # Búsqueda corta determinista (sin LLM)
    best = None
    for hold in range(3, 8):
        divert = 9 - hold
        truck_wait = hold * 3.2 + divert * 1.2
        crew_wait = 1.5
        set_risk = shift_h * 0.08
        cost = (
            truck_wait * TRUCK_WAIT_USD_PER_H
            + crew_wait * CREW_WAIT_USD_PER_H
            + set_risk * SET_IDLE_USD_PER_H
            + IMPLEMENT_USD
        )
        cand = {
            "hold": hold,
            "divert": divert,
            "truck_wait": truck_wait,
            "crew_wait": crew_wait,
            "set_risk": set_risk,
            "cost": cost,
        }
        if best is None or cand["cost"] < best["cost"]:
            best = cand
    assert best is not None
    improves = best["cost"] < noop_cost - 1e-6 and best["cost"] < hist_cost - 1e-6
    payload = {
        "id": "B_sistema",
        "title": "Mejor del sistema",
        "summary": (
            f"Replan: frenar {best['hold']}, desviar {best['divert']}, turno B anticipado."
            if improves
            else "Sin mejora justificable frente al histórico / no actuar."
        ),
        "actions": [
            f"Frenar {best['hold']} camiones en acopio",
            f"Desviar {best['divert']} a PAD C",
            "Cuadrilla wireline → turno B",
        ],
        "metrics": {
            "trucks_out_of_window_after": 0 if improves else 9,
            "truck_wait_h": best["truck_wait"],
            "crew_wait_h": best["crew_wait"],
            "set_idle_risk_h": best["set_risk"],
            "cost_usd": round(best["cost"], 2),
            "saving_vs_noop_usd": round(noop_cost - best["cost"], 2),
            "saving_vs_historico_usd": round(hist_cost - best["cost"], 2),
        },
        "provenance": asdict(
            Provenance(
                "Evaluación determinística hold/divert (motor demo L17)",
                "SIMULATED",
                "flowiq_core/l17_demo.py::_system_option",
            )
        ),
        "show": bool(improves),
        "abstain": not bool(improves),
    }
    return payload


def build_demo(message: str | None = None) -> dict[str, Any]:
    calib = _calib()
    p50 = float(calib["arena_tn_per_stage"]["p50"])
    parsed = parse_program_change(
        message
        or "el set 3 arranca el jueves, el PAD no está liberado"
    )
    shift_h = float(parsed["shift_h"])
    impact = _impact(shift_h)
    noop = float(impact["cost_do_nothing_usd"])
    opt_a = _historical_option(shift_h, noop)
    opt_b = _system_option(shift_h, noop, float(opt_a["metrics"]["cost_usd"]))

    recommended = "A_historico"
    if opt_b["show"]:
        recommended = "B_sistema"

    return {
        "persona": {
            "name": "Laura",
            "role": "Coordinadora de arena",
            "context": "Set 3 · PAD B · martes 02:10",
        },
        "trigger": parsed,
        "calibration": {
            "arena_tn_per_stage_p50": p50,
            "n_calibration": calib.get("n_calibration"),
            "sha256": calib.get("sha256"),
            "classification": "DERIVED",
            "source": "Adjunto IV · Secretaría de Energía",
            "stages_per_day": stages_per_day_assumption(),
            "stages_per_day_classification": "ASSUMPTION",
            "truck_capacity_t": TRUCK_CAPACITY_T,
            "travel_h_planned": TRAVEL_H_PLANNED,
            "travel_h_observed": TRAVEL_H_OBSERVED,
            "travel_classification": "REFERENCE",
        },
        "costs_assumption": {
            "set_idle_usd_per_h": SET_IDLE_USD_PER_H,
            "truck_wait_usd_per_h": TRUCK_WAIT_USD_PER_H,
            "crew_wait_usd_per_h": CREW_WAIT_USD_PER_H,
            "implement_usd": IMPLEMENT_USD,
            "rule": "El set parado / riesgo de set CUESTA; nunca se cuenta como ahorro.",
        },
        "impact": impact,
        "options": {
            "historical": opt_a,
            "system": opt_b,
        },
        "recommended_option_id": recommended,
        "decision": {
            "actor": "Laura",
            "rule": "FlowIQ propone; una persona decide. No despacha solo.",
        },
        "messages_if_apply": [
            {
                "to": "Transportista arena",
                "body": (
                    f"Cambio Set 3 PAD B (+{shift_h:.0f} h). "
                    f"Frenar acopio / desviar según plan aprobado por Laura. "
                    f"No acelerar viajes ni romper HOS."
                ),
            },
            {
                "to": "Jefe cuadrilla wireline",
                "body": f"Set 3 corre +{shift_h:.0f} h. Pasar a turno B. Confirmar asistencia.",
            },
        ],
        "honesty": {
            "real_public": "Adjunto IV (arena/etapa calibrada)",
            "simulated": "Programa del set, posiciones de camiones, cuadrillas, costos de espera",
            "not_included": "Google Maps / routing; TMS comercial; GPS real",
        },
    }
