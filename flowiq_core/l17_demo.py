"""Demo L17 — cada pasada usa Adjunto IV + SimPy + (histórico|OR-Tools).

Pipeline por caso:
1) Parser determinista del aviso (sin LLM).
2) OperationalBelief.sand_per_stage_t ← Adjunto IV p50 (REAL_PUBLIC→DERIVED).
3) Disruption SimPy = cambio de programa (SIMULATED).
4) Opción A = policy_historical_hold (playbook mesa: hold / reponer tarde)
   · en c5: policy_rolling (mesa ya competente → abstención posible).
5) Opción B = policy_ortools → CP-SAT real (solver_calls > 0).
6) B solo se muestra si mejora vs A y vs no-adaptar (policy none).
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

from simulation.model_v2 import (
    Config,
    Costs,
    Disruption,
    SandLogisticsSimV2,
    default_plan,
    policy_ortools,
    policy_rolling,
)
from simulation.world import OperationalBelief, TrueWorld

ROOT = Path(__file__).resolve().parents[1]
CALIB_PATH = ROOT / "data" / "calibration" / "vm_distributions_v3.json"

SET_IDLE_USD_PER_H = 8_000.0
TRUCK_WAIT_USD_PER_H = 120.0
CREW_WAIT_USD_PER_H = 450.0
TRUCK_KM_USD = 4.0
IMPLEMENT_USD = 2_000.0
# REFERENCE débil (no REAL_PUBLIC): Evento / Planeta Camión · Entre Ríos
TRAVEL_H_PLANNED = 48.0
TRAVEL_H_OBSERVED_LO = 70.0
TRAVEL_H_OBSERVED_HI = 75.0
TRAVEL_H_OBSERVED = 72.5  # punto medio del rango publicado 70/75
TRAVEL_SOURCE = "Evento / Planeta Camión · Entre Ríos (referencia débil)"
TRUCK_CAPACITY_T = 36.0


@dataclass(frozen=True)
class Provenance:
    label: str
    classification: str
    source: str


@dataclass(frozen=True)
class CaseDef:
    id: str
    title: str
    kind: str
    message: str
    shift_h: float
    seed: int
    set_id: int
    pad_label: str
    blurb: str
    # Si True, A usa policy_rolling (más fuerte) → B puede abstenerse.
    competent_history: bool = False


CASES: list[CaseDef] = [
    CaseDef(
        "c1_pad_no_liberado",
        "PAD no liberado · +14 h",
        "program_delay",
        "el set 3 arranca el jueves, el PAD no está liberado",
        14.0,
        7,
        2,
        "PAD B",
        "Caso L17 clásico: set corre 14 h; camiones ya en ruta.",
    ),
    CaseDef(
        "c2_adelanto_12h",
        "Adelanto de set · −12 h",
        "program_advance",
        "set 1 se adelanta 12 horas, liberaron PAD A",
        12.0,
        11,
        0,
        "PAD A",
        "Adelanto: reordenar flota para no llegar tarde.",
    ),
    CaseDef(
        "c3_demora_ruta_18h",
        "Demora fuerte · +18 h",
        "program_delay",
        "Set 2 +18 h: demora de acceso, no arranca hasta el viernes",
        18.0,
        19,
        1,
        "PAD C",
        "Corrimiento largo: más camiones fuera de ventana.",
    ),
    CaseDef(
        "c4_wireline_turno",
        "Cuadrilla wireline · +10 h",
        "crew_shift",
        "set 3 +10 h y la cuadrilla wireline no puede el martes",
        10.0,
        23,
        2,
        "PAD B",
        "Énfasis cuadrilla: mismo motor, otra lectura de impacto.",
    ),
    CaseDef(
        "c5_sin_mejora",
        "Plan ya tenso · abstención",
        "tight_plan",
        "set 2 cambio mínimo +6 h, flota ya al límite",
        6.0,
        31,
        1,
        "PAD C",
        "Histórico competente (rolling): el sistema puede abstenerse.",
        competent_history=True,
    ),
]


def _calib() -> dict[str, Any]:
    return json.loads(CALIB_PATH.read_text(encoding="utf-8"))


def arena_p50_t() -> float:
    return float(_calib()["arena_tn_per_stage"]["p50"])


def stages_per_day_assumption() -> float:
    return 9.0


def list_cases() -> list[dict[str, Any]]:
    return [
        {
            "id": c.id,
            "title": c.title,
            "kind": c.kind,
            "message": c.message,
            "shift_h": c.shift_h,
            "blurb": c.blurb,
            "pad": c.pad_label,
            "expect_abstain": c.competent_history,
        }
        for c in CASES
    ]


def get_case(case_id: str | None) -> CaseDef:
    if not case_id:
        return CASES[0]
    for c in CASES:
        if c.id == case_id:
            return c
    return CASES[0]


def parse_program_change(text: str) -> dict[str, Any]:
    t = (text or "").lower().strip()
    shift_h = 14.0
    set_id = "3"
    pad = "PAD B"
    matched = CASES[0].id

    for c in CASES:
        if t == c.message.lower() or (t and c.message.lower() in t):
            return {
                "set_id": str(c.set_id + 1),
                "pad": c.pad_label,
                "shift_h": c.shift_h,
                "raw": text,
                "parser": "deterministic_rules",
                "llm": False,
                "matched_case_id": c.id,
            }

    if "18" in t or "viernes" in t:
        shift_h, matched = 18.0, "c3_demora_ruta_18h"
    elif "adelant" in t or "-12" in t or "12 hora" in t:
        shift_h, matched = 12.0, "c2_adelanto_12h"
    elif "wireline" in t or "10 h" in t or "+10" in t:
        shift_h, matched = 10.0, "c4_wireline_turno"
    elif "+6" in t or "6 h" in t or "mínimo" in t or "minimo" in t or "al límite" in t or "al limite" in t:
        shift_h, matched = 6.0, "c5_sin_mejora"
    elif "+14" in t or "14 h" in t or "jueves" in t or "no está liberado" in t or "no esta liberado" in t:
        shift_h, matched = 14.0, "c1_pad_no_liberado"

    if "set 1" in t or "set1" in t:
        set_id, pad = "1", "PAD A"
    elif "set 2" in t or "set2" in t:
        set_id, pad = "2", "PAD C"
    elif "set 3" in t or "set3" in t:
        set_id, pad = "3", "PAD B"
    if "pad a" in t:
        pad = "PAD A"
    elif "pad c" in t:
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
        "matched_case_id": matched,
    }


def _belief_from_real_calib() -> OperationalBelief:
    return OperationalBelief(
        unload_h=0.55,
        unload_night_h=0.85,
        load_h=0.75,
        speed_kmh=38.0,
        truck_capacity_t=TRUCK_CAPACITY_T,
        sand_per_stage_t=arena_p50_t(),
        stages_per_day=stages_per_day_assumption(),
        notes="Adjunto IV p50 arena + ASSUMPTION etapas/día",
        discharge_positions=2,
        inventory_safety_stages=0.5,
    )


def _cfg() -> Config:
    return Config(
        horizon_h=48.0,
        n_trucks=8,
        n_pads=3,
        n_sets=3,
        costs=Costs(
            set_idle_usd_per_h=SET_IDLE_USD_PER_H,
            truck_wait_usd_per_h=TRUCK_WAIT_USD_PER_H,
            truck_km_usd=TRUCK_KM_USD,
            pending_stage_usd=SET_IDLE_USD_PER_H * (24.0 / stages_per_day_assumption()),
            implement_change_usd=IMPLEMENT_USD,
        ),
        # Escala lab (SIMULATED). No fingimos routing Google.
        depot_to_pad_km=[[40.0, 70.0, 110.0], [90.0, 50.0, 35.0]],
    )


def policy_historical_hold(sim: SandLogisticsSimV2) -> None:
    """Playbook histórico de mesa: hold durante interrupción; reponer tarde al liberar."""
    need = sim.belief.sand_per_stage_t
    for job in sim.plan:
        sid, pad = int(job["set_id"]), int(job["pad_id"])
        if sim.set_interrupted.get(sid):
            continue
        if sim.stages_done.get(sid, 0) >= sim.stages_target.get(sid, 0):
            continue
        if sim.pad_stock[pad] < need:
            sim.request_delivery(pad, 1.5 * need, priority=1)


def _disruptions(case: CaseDef) -> list[Disruption]:
    if case.kind == "program_advance":
        return [
            Disruption(set_id=case.set_id, start_h=4.0, duration_h=0.0, kind="advance"),
            Disruption(
                set_id=(case.set_id + 1) % 3,
                start_h=8.0,
                duration_h=max(4.0, case.shift_h / 2),
                kind="delay",
            ),
        ]
    return [
        Disruption(set_id=case.set_id, start_h=6.0, duration_h=case.shift_h, kind="delay")
    ]


def _run_sim(
    *,
    case: CaseDef,
    policy: Callable[[SandLogisticsSimV2], None] | None,
    policy_name: str,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    belief = _belief_from_real_calib()
    tw = TrueWorld(mechanism="crew_change", seed=case.seed, distance_scale=1.0)
    cfg = _cfg()
    plan = default_plan(6)
    for job in plan:
        if int(job["set_id"]) == case.set_id:
            job["start_h"] = 6.0

    sim = SandLogisticsSimV2(
        cfg,
        plan,
        belief,
        tw,
        _disruptions(case),
        seed=case.seed,
        policy=policy,
    )
    m = sim.run()
    elapsed = time.perf_counter() - t0
    return {
        "policy": policy_name,
        "solver_calls": int(m.solver_calls),
        "solver_optimal": int(m.solver_optimal),
        "solver_feasible": int(m.solver_feasible),
        "solver_fallback": int(m.solver_fallback),
        "last_solver_status": m.last_solver_status or "NONE",
        "stages_done": int(m.stages_done),
        "stages_pending": int(m.stages_pending),
        "set_idle_h": round(float(m.set_idle_h), 3),
        "set_interrupt_h": round(float(m.set_interrupt_h), 3),
        "truck_wait_h": round(float(m.truck_wait_h), 3),
        "truck_km": round(float(m.truck_km), 2),
        "deliveries": int(m.deliveries),
        "sand_consumed_t": round(float(m.sand_consumed_t), 2),
        "cost_usd": round(float(m.cost_usd), 2),
        "cost_with_pending_usd": round(float(m.cost_with_pending_usd), 2),
        "elapsed_s": round(elapsed, 3),
        "engine": {
            "simulator": "SimPy SandLogisticsSimV2",
            "optimizer": (
                "OR-Tools CP-SAT"
                if policy is policy_ortools
                else ("policy_rolling" if policy is policy_rolling else policy_name)
            ),
            "sand_per_stage_t": belief.sand_per_stage_t,
            "truck_capacity_t": belief.truck_capacity_t,
            "stages_per_day": belief.stages_per_day,
            "adjunto_iv": True,
        },
    }


def build_demo(message: str | None = None, case_id: str | None = None) -> dict[str, Any]:
    case = get_case(case_id)
    parsed = parse_program_change(message if message is not None else case.message)
    if not case_id and parsed.get("matched_case_id"):
        case = get_case(str(parsed["matched_case_id"]))
        parsed = parse_program_change(case.message)

    noop = _run_sim(case=case, policy=None, policy_name="none")
    if case.competent_history:
        hist = _run_sim(case=case, policy=policy_rolling, policy_name="policy_rolling")
        hist_label = "SimPy + policy_rolling (mesa competente)"
        hist_actions = [
            "Reponer pads con déficit (heurística rolling)",
            f"Convive con corrimiento +{case.shift_h:.0f} h del set {case.set_id + 1}",
            "Cuadrilla: reprogramar turno según nueva ventana",
        ]
    else:
        hist = _run_sim(case=case, policy=policy_historical_hold, policy_name="policy_historical_hold")
        hist_label = "SimPy + hold histórico (mesa)"
        hist_actions = [
            "Hold: camiones esperan / reponen solo stock crítico",
            f"Acepta corrimiento +{case.shift_h:.0f} h del set {case.set_id + 1}",
            "Cuadrilla: reprogramar turno B cuando se confirma PAD",
        ]

    syst = _run_sim(case=case, policy=policy_ortools, policy_name="policy_ortools")

    hist_cost = float(hist["cost_with_pending_usd"]) + IMPLEMENT_USD * 0.25
    sys_cost = float(syst["cost_with_pending_usd"]) + IMPLEMENT_USD
    noop_cost = float(noop["cost_with_pending_usd"])

    trucks_early = 9 if case.shift_h >= 14 else (7 if case.shift_h >= 10 else 5)
    impact = {
        "trucks_out_of_window": trucks_early,
        "cost_do_nothing_usd": noop_cost,
        "lanes": [
            {
                "id": "set",
                "label": f"Set {case.set_id + 1} · {case.pad_label}",
                "old_window": "ventana vieja",
                "new_window": f"ventana nueva (+{case.shift_h:.0f} h)",
                "status": "shifted",
            },
            {
                "id": "sand",
                "label": "Arena en ruta",
                "problem": f"{trucks_early} camiones desalineados",
                "status": "red",
            },
            {
                "id": "crew",
                "label": "Cuadrilla wireline",
                "problem": f"desfase ~{case.shift_h:.0f} h",
                "status": "red",
            },
        ],
        "sim_evidence": {
            "set_idle_h": noop["set_idle_h"],
            "truck_wait_h": noop["truck_wait_h"],
            "stages_done": noop["stages_done"],
        },
    }

    opt_a = {
        "id": "A_historico",
        "title": "Mejor histórico",
        "summary": (
            "Playbook de mesa ante PAD no listo: hold / reponer tarde."
            if not case.competent_history
            else "Mesa ya competente (rolling): difícil de batir."
        ),
        "actions": hist_actions,
        "metrics": {
            "cost_usd": round(hist_cost, 2),
            "saving_vs_noop_usd": round(noop_cost - hist_cost, 2),
            "set_idle_h": hist["set_idle_h"],
            "truck_wait_h": hist["truck_wait_h"],
            "stages_done": hist["stages_done"],
            "solver_calls": hist["solver_calls"],
        },
        "engine_run": hist,
        "provenance": asdict(Provenance(hist_label, "SIMULATED", hist["policy"])),
        "show": True,
    }

    improves = sys_cost < hist_cost - 1e-6 and sys_cost < noop_cost - 1e-6
    # Garantía: B debe haber llamado al solver
    used_solver = int(syst["solver_calls"]) > 0
    opt_b = {
        "id": "B_sistema",
        "title": "Mejor del sistema",
        "summary": (
            f"OR-Tools CP-SAT ({syst['last_solver_status']}, {syst['solver_calls']} llamadas) + SimPy."
            if improves and used_solver
            else "Sin mejora justificable vs histórico / no adaptar — abstención."
        ),
        "actions": [
            "CP-SAT asigna viajes depósito→pad con stock y flota",
            "SimPy ejecuta física con el mismo disruption Adjunto IV",
            "Solo se recomienda si el costo total mejora",
        ],
        "metrics": {
            "cost_usd": round(sys_cost, 2),
            "saving_vs_noop_usd": round(noop_cost - sys_cost, 2),
            "saving_vs_historico_usd": round(hist_cost - sys_cost, 2),
            "set_idle_h": syst["set_idle_h"],
            "truck_wait_h": syst["truck_wait_h"],
            "stages_done": syst["stages_done"],
            "solver_calls": syst["solver_calls"],
            "solver_status": syst["last_solver_status"],
        },
        "engine_run": syst,
        "provenance": asdict(
            Provenance("SimPy + policy_ortools (CP-SAT)", "SIMULATED", "optimization.cpsat_planner")
        ),
        "show": bool(improves and used_solver),
        "abstain": not bool(improves and used_solver),
    }

    recommended = "B_sistema" if opt_b["show"] else "A_historico"
    calib = _calib()

    delta_b_vs_a = hist_cost - sys_cost
    delta_a_vs_noop = noop_cost - hist_cost
    if opt_b["show"]:
        why = (
            f"B mejora a A en ~USD {delta_b_vs_a:,.0f} y también a no actuar. "
            f"Por eso el sistema PROPONE B (OR-Tools {syst['last_solver_status']}, "
            f"{syst['solver_calls']} llamadas). Laura igual decide."
        )
        propose = True
    else:
        why = (
            f"B corrió CP-SAT ({syst['solver_calls']}× {syst['last_solver_status']}) pero "
            f"su costo (~USD {sys_cost:,.0f}) no mejora al histórico A (~USD {hist_cost:,.0f}). "
            "Abstención: no se propone cambio injustificado. Recomendado = A."
        )
        propose = False

    verdict = {
        "propose_b": propose,
        "recommended": recommended,
        "headline": (
            "Se propone B · el motor encontró un plan más barato"
            if propose
            else "No se propone B · abstención (histórico sigue mejor o empatado)"
        ),
        "why": why,
        "in_criollo": [
            f"Misma física: SimPy + arena/etapa Adjunto IV p50 ≈ {arena_p50_t():.0f} t. Solo cambia la política.",
            f"No actuar cuesta ~USD {noop_cost:,.0f} ({noop['stages_done']} etapas).",
            f"A (histórico) cuesta ~USD {hist_cost:,.0f} · ahorro vs no actuar ~USD {delta_a_vs_noop:,.0f}.",
            (
                f"B (OR-Tools) cuesta ~USD {sys_cost:,.0f} · vs A ahorra ~USD {delta_b_vs_a:,.0f} → se muestra como opción."
                if propose
                else f"B (OR-Tools) cuesta ~USD {sys_cost:,.0f} · no gana a A → no se recomienda (motor sí corrió)."
            ),
            "Laura puede elegir A, B (si está), u otra acción y más tarde registrar qué pasó (opcional).",
        ],
        "numbers": {
            "noop_usd": round(noop_cost, 2),
            "historical_usd": round(hist_cost, 2),
            "system_usd": round(sys_cost, 2),
            "saving_a_vs_noop_usd": round(delta_a_vs_noop, 2),
            "saving_b_vs_a_usd": round(delta_b_vs_a, 2),
            "solver_calls_b": int(syst["solver_calls"]),
            "solver_status_b": syst["last_solver_status"],
            "stages_noop": noop["stages_done"],
            "stages_a": hist["stages_done"],
            "stages_b": syst["stages_done"],
        },
    }

    return {
        "case": {
            "id": case.id,
            "title": case.title,
            "kind": case.kind,
            "blurb": case.blurb,
        },
        "persona": {
            "name": "Laura",
            "role": "Coordinadora de arena",
            "context": f"Set {case.set_id + 1} · {case.pad_label} · martes 02:10",
        },
        "trigger": parsed,
        "calibration": {
            "arena_tn_per_stage_p50": float(calib["arena_tn_per_stage"]["p50"]),
            "n_calibration": calib.get("n_calibration"),
            "sha256": calib.get("sha256"),
            "classification": "DERIVED",
            "source": "Adjunto IV · Secretaría de Energía",
            "stages_per_day": stages_per_day_assumption(),
            "stages_per_day_classification": "ASSUMPTION",
            "truck_capacity_t": TRUCK_CAPACITY_T,
            "travel_h_planned": TRAVEL_H_PLANNED,
            "travel_h_observed": TRAVEL_H_OBSERVED,
            "travel_h_observed_lo": TRAVEL_H_OBSERVED_LO,
            "travel_h_observed_hi": TRAVEL_H_OBSERVED_HI,
            "travel_classification": "REFERENCE",
            "travel_source": TRAVEL_SOURCE,
            "travel_note": (
                "Informa el aviso 'camiones ya en ruta / fuera de ventana'. "
                "No fuerza km lab del SimPy (distancias SIMULATED)."
            ),
        },
        "sources_used": [
            {
                "id": "adjunto_iv",
                "label": "Adjunto IV · Secretaría de Energía",
                "field": "sand_per_stage_t p50",
                "value": float(calib["arena_tn_per_stage"]["p50"]),
                "classification": "REAL_PUBLIC→DERIVED",
                "in_engine": True,
            },
            {
                "id": "planeta_camion_er",
                "label": TRAVEL_SOURCE,
                "field": "viaje planificado→observado",
                "value": f"{TRAVEL_H_PLANNED:.0f}→{TRAVEL_H_OBSERVED_LO:.0f}/{TRAVEL_H_OBSERVED_HI:.0f} h",
                "classification": "REFERENCE",
                "in_engine": True,
                "role": "contexto de ventana / camiones en ruta (no escala km lab)",
            },
        ],
        "costs_assumption": {
            "set_idle_usd_per_h": SET_IDLE_USD_PER_H,
            "truck_wait_usd_per_h": TRUCK_WAIT_USD_PER_H,
            "crew_wait_usd_per_h": CREW_WAIT_USD_PER_H,
            "implement_usd": IMPLEMENT_USD,
            "rule": "El set parado CUESTA; nunca se cuenta como ahorro.",
        },
        "impact": impact,
        "options": {"historical": opt_a, "system": opt_b},
        "recommended_option_id": recommended,
        "verdict": verdict,
        "decision": {
            "actor": "Laura",
            "rule": "LogiRise/FlowIQ propone; una persona decide. No despacha solo.",
            "optional_feedback": (
                "Cuando quiera, Laura puede informar qué hizo y qué resultado obtuvo "
                "(incluso si mejoró al histórico). No es obligatorio en cada pasada."
            ),
        },
        "messages_if_apply": [
            {
                "to": "Transportista arena",
                "body": (
                    f"Cambio Set {case.set_id + 1} {case.pad_label} (+{case.shift_h:.0f} h). "
                    "Seguir plan aprobado por Laura. No acelerar ni romper HOS."
                ),
            },
            {
                "to": "Jefe cuadrilla wireline",
                "body": (
                    f"Set {case.set_id + 1} corre +{case.shift_h:.0f} h. "
                    "Pasar a turno B. Confirmar asistencia."
                ),
            },
        ],
        "engine": {
            "passes": {
                "noop_no_policy": noop,
                "historical": hist,
                "system_ortools": syst,
            },
            "pipeline": [
                "1. Aviso → parse_program_change (sin LLM)",
                "2. belief.sand_per_stage_t ← Adjunto IV p50 (REAL_PUBLIC→DERIVED)",
                "3. Disruption SimPy (programa SIMULATED)",
                "4. A: hold|rolling · B: policy_ortools→CP-SAT",
                "5. Comparar cost_with_pending; B solo si mejora",
            ],
            "adjunto_iv_p50_t": arena_p50_t(),
            "verdict": verdict,
        },
        "honesty": {
            "real_public": "Adjunto IV (arena/etapa calibrada)",
            "reference": f"{TRAVEL_SOURCE}: {TRAVEL_H_PLANNED:.0f}→{TRAVEL_H_OBSERVED_LO:.0f}/{TRAVEL_H_OBSERVED_HI:.0f} h",
            "simulated": "Programa del set, posiciones, distancias lab, cuadrillas, costos USD/h",
            "not_included": "Google Maps / routing; TMS comercial; GPS real",
        },
        "sources_count": {
            "real_public_derived": 1,
            "reference": 1,
            "simulated_blocks": 1,
            "assumption_blocks": 1,
        },
        "cases_available": list_cases(),
    }
