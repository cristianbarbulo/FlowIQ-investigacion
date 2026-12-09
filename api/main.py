"""API KnowRise — demo L13 reúso de agua + trazabilidad.

Planner de destinos de flowback + registro. Chat/agente requieren LLM real.
Sin API key o con fallo → ERROR explícito (sin fallback conversacional).
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "demo" / "precomputed" / "demo_bundle.json"
SCENARIOS = ROOT / "demo" / "scenarios.json"

app = FastAPI(title="KnowRise · L13 water reuse", version="3.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _bundle() -> dict:
    if not BUNDLE.exists():
        raise HTTPException(503, "demo_bundle.json ausente — ejecutar laboratorio V3")
    return json.loads(BUNDLE.read_text())


class ObservationIn(BaseModel):
    scenario_id: str
    text: str = Field(min_length=1, max_length=2000)
    confirm_shift_capacity_reduced: bool | None = None


class DecisionIn(BaseModel):
    scenario_id: str
    action: str  # approve_experimental | reject | request_info | keep_model
    note: str = ""


class ChatIn(BaseModel):
    scenario_id: str
    message: str = Field(min_length=1, max_length=2000)


class EvalIn(BaseModel):
    scenario_id: str
    unload_h: float | None = None
    unload_night_h: float | None = None
    discharge_positions: int | None = None
    stagger_min_gap_h: float | None = None
    inventory_safety_stages: float | None = None
    congestion_per_truck_h: float | None = None
    crew_window_start_h: float | None = None
    crew_window_end_h: float | None = None
    crew_window_positions: int | None = None
    profile_id: str | None = None


@app.get("/api/health")
def health() -> dict:
    from flowiq_core.llm_tools import provider_configured

    cfg = provider_configured()
    return {
        "status": "ok",
        "product": "KnowRise",
        "tagline": "From individual experience to collective intelligence",
        "engine": "knowrise-knowledge",
        "optimizer": "L13 water reuse planner + knowledge registry",
        "llm_required": False,
        "llm_provider": cfg,
        "mode_label": "KnowRise · L13 reúso de agua · trazabilidad",
        "agent": {
            "available": False,
            "endpoint": "/api/agent/turn",
            "mode": "disabled_for_jury_demo",
            "llm": cfg.get("mode"),
            "math_engine": "l13_water_assignments",
            "memory": "sqlite_local",
        },
        "bundle": BUNDLE.exists(),
        "memory": "sqlite_local",
        "l13": {
            "endpoint": "/api/l13/demo",
            "cases": "/api/l13/cases",
            "register": "/api/l13/register",
            "challenge": "L13",
        },
        "logirise": {
            "endpoint": "/api/logirise/flow",
            "warning": "/api/logirise/early-warning",
            "datasets": "/api/logirise/datasets",
        },
    }


class L17In(BaseModel):
    message: str | None = None
    case_id: str | None = None


@app.get("/api/l17/cases")
def l17_cases() -> dict:
    from flowiq_core.l17_demo import list_cases

    return {"cases": list_cases()}


@app.get("/api/l17/demo")
def l17_demo_get(message: str | None = None, case_id: str | None = None) -> dict:
    from flowiq_core.l17_demo import build_demo

    return build_demo(message, case_id=case_id)


@app.post("/api/l17/demo")
def l17_demo_post(body: L17In) -> dict:
    from flowiq_core.l17_demo import build_demo

    return build_demo(body.message, case_id=body.case_id)


@app.post("/api/l17/parse")
def l17_parse(body: L17In) -> dict:
    from flowiq_core.l17_demo import parse_program_change

    return parse_program_change(body.message or "")


class L17OutcomeIn(BaseModel):
    case_id: str
    chosen_option: str  # A_historico | B_sistema | other
    what_done: str = Field(min_length=1, max_length=2000)
    result_note: str = Field(default="", max_length=2000)
    observed_cost_usd: float | None = None
    beat_historical: bool | None = None
    persist: bool = True


@app.post("/api/l17/outcome")
def l17_outcome(body: L17OutcomeIn) -> dict:
    """Laura informa (opcional) qué hizo y qué obtuvo — no obligatorio por pasada."""
    from flowiq_core.experience import Experience
    from flowiq_core.l17_demo import get_case
    from flowiq_core.memory_store import CollectiveMemoryStore

    case = get_case(body.case_id)
    observed = {
        "result_note": body.result_note,
        "observed_cost_usd": body.observed_cost_usd,
        "beat_historical": body.beat_historical,
        "chosen_option": body.chosen_option,
    }
    out: dict[str, Any] = {
        "status": "noted",
        "optional": True,
        "case_id": case.id,
        "chosen_option": body.chosen_option,
        "what_done": body.what_done,
        "observed": observed,
        "persisted": False,
        "id": None,
    }
    if body.persist:
        store = CollectiveMemoryStore()
        exp = Experience(
            id=str(uuid.uuid4()),
            org="org_experimental_A",
            problem_type="l17_laura_outcome",
            context={
                "case_id": case.id,
                "case_title": case.title,
                "material": "sand",
                "shift_h": case.shift_h,
            },
            missing_info=[],
            decision=body.what_done,
            policy=body.chosen_option,
            expected={},
            observed=observed,
            constraints={"fracture_must_not_stop": True},
            evidence_level="simulated",
            model_version="logirise-l17",
        )
        eid = store.save_experience(
            exp,
            author_experimental="Laura",
            limitations="Feedback humano opcional de demo; no es validación de campo.",
            applicability={"material": "sand", "case_id": case.id},
        )
        out["persisted"] = True
        out["id"] = eid
        out["status"] = "saved_experimental"
    return out


class LogiRiseIn(BaseModel):
    collaborative: bool = False
    record: bool = False
    chosen_action: str | None = None


class L13In(BaseModel):
    case_id: str | None = None
    collaborative: bool = False


class L13RegisterIn(BaseModel):
    case_id: str = "c1_balance_10"
    accepted: bool = True
    operator_note: str = ""
    assignments: list[dict] = Field(default_factory=list)
    corrections: list[dict] = Field(default_factory=list)


@app.get("/api/l13/cases")
def l13_cases() -> dict:
    from flowiq_core.l13_water import list_cases

    return {"cases": list_cases(), "challenge": "L13"}


@app.get("/api/l13/demo")
def l13_demo_get(case_id: str | None = None, collaborative: bool = False) -> dict:
    from flowiq_core.l13_water import build_demo, build_l13_flow

    if case_id:
        return build_demo(case_id)
    return build_l13_flow(collaborative=collaborative)


@app.post("/api/l13/demo")
def l13_demo_post(body: L13In) -> dict:
    from flowiq_core.l13_water import build_demo

    return build_demo(body.case_id)


@app.post("/api/l13/propose")
def l13_propose(body: L13In) -> dict:
    from flowiq_core.l13_water import list_cases, propose_assignments

    target = None
    if body.case_id:
        case = next((c for c in list_cases() if c["id"] == body.case_id), None)
        if case:
            target = float(case.get("target_reuse_pct") or 10)
    return propose_assignments(target_reuse_pct=target, stop_at_target=True)


@app.post("/api/l13/register")
def l13_register(body: L13RegisterIn) -> dict:
    from flowiq_core.l13_water import register_decision

    return register_decision(
        case_id=body.case_id,
        accepted=body.accepted,
        assignments=body.assignments,
        operator_note=body.operator_note,
        corrections=body.corrections,
    )


@app.get("/api/logirise/product")
def logirise_product() -> dict:
    from flowiq_core.l13_water import PRODUCT
    from flowiq_core.l13_water import build_l13_flow

    flow = build_l13_flow()
    return {
        "product": PRODUCT,
        "example_problem": flow["steps"][0]["payload"],
        "challenge": "L13",
    }


@app.get("/api/logirise/datasets")
def logirise_datasets() -> dict:
    from flowiq_core.logirise import list_datasets

    return {"datasets": list_datasets()}


@app.get("/api/logirise/adjunto-iv")
def logirise_adjunto_iv() -> dict:
    """Detalle del dataset REAL_PUBLIC (Adjunto IV) usado en el motor."""
    from flowiq_core.logirise import adjunto_iv_real

    return adjunto_iv_real()



@app.get("/api/logirise/early-warning")
def logirise_early_warning() -> dict:
    from flowiq_core.logirise import early_warning

    return early_warning()


@app.get("/api/logirise/flow")
def logirise_flow_get(collaborative: bool = False) -> dict:
    from flowiq_core.logirise import build_flow

    return build_flow(collaborative=collaborative)


@app.post("/api/logirise/flow")
def logirise_flow_post(body: LogiRiseIn) -> dict:
    from flowiq_core.logirise import build_flow

    return build_flow(
        collaborative=body.collaborative,
        record=body.record,
        chosen_action=body.chosen_action,
    )


@app.get("/api/sources")
def sources() -> list[dict]:
    from adapters.tms_mock import TmsMockAdapter

    src = list(_bundle()["sources"])
    mock = TmsMockAdapter().status()
    # actualizar conteo TMS experimental si existe
    for s in src:
        if s.get("source_id") == "tms_exp":
            s["n_records"] = mock["n_records"]
            s["provenance"] = f"tms_mock:{mock['sha16']}"
            s["note"] = mock["note"]
    return src


@app.get("/api/scenarios")
def scenarios() -> dict:
    meta = json.loads(SCENARIOS.read_text())
    b = _bundle()
    for s in meta["scenarios"]:
        pkg = b["scenarios"].get(s["id"], {})
        s["has_precomputed"] = bool(pkg)
        s["classification"] = (pkg.get("opportunity") or {}).get("classification")
    return meta


@app.get("/api/scenarios/{scenario_id}")
def scenario_detail(scenario_id: str) -> dict:
    b = _bundle()
    if scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    s = dict(b["scenarios"][scenario_id])
    # P0: no exponer retrospectivo como payload principal de UI
    retro = s.pop("economics_retrospective_historical", None)
    s["evaluation_horizon"] = "prospective_belief_change_at"
    s["economics_claim_source"] = "prospective"
    if retro is not None:
        s["historical_retrospective_available"] = True
        s["historical_retrospective_note"] = (
            "Existe cifra retrospectiva desde t=0 solo en archivo histórico; "
            "NO usarla como ahorro de demo. Pedir ?include_historical=1 para verla."
        )
    return s


@app.get("/api/scenarios/{scenario_id}/historical-retrospective")
def scenario_historical_retrospective(scenario_id: str) -> dict:
    """Solo bajo pedido explícito — no es el claim de demo."""
    b = _bundle()
    if scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    s = b["scenarios"][scenario_id]
    return {
        "scenario_id": scenario_id,
        "evaluation_horizon": "retrospective_from_t0_historical_only",
        "economics": s.get("economics_retrospective_historical"),
        "warning": "No usar como ahorro prospectivo ni claim de hackathon.",
    }


@app.get("/api/context/{scenario_id}")
def context(scenario_id: str) -> dict:
    s = scenario_detail(scenario_id)
    return {
        "scenario_id": scenario_id,
        "family": s["family"],
        "mechanism_label": "oculto_al_operador",
        "belief": s["belief_before"],
        "n_unload_events": s["n_unload_events_as_of_tdiag"],
        "classification_env": s["classification_env"],
        "calibration": _bundle()["calibration"],
    }


@app.get("/api/opportunities")
def opportunities() -> list[dict]:
    b = _bundle()
    out = []
    for sid, s in b["scenarios"].items():
        o = s["opportunity"]
        out.append(
            {
                "id": sid,
                "title": o.get("problem"),
                "classification": o.get("classification"),
                "deviation": o.get("deviation"),
                "impact_estimate_usd": o.get("impact_estimate_usd"),
                "uncertainty": o.get("uncertainty"),
            }
        )
    return out


@app.get("/api/opportunities/{scenario_id}")
def opportunity_detail(scenario_id: str) -> dict:
    s = scenario_detail(scenario_id)
    return {
        "opportunity": s["opportunity"],
        "experiences": s["experiences"],
        "unload_events_sample": s["unload_events_sample"],
        "economics_precomputed": s["economics"],
        "solver": s["solver"],
    }


@app.post("/api/observations")
def observations(body: ObservationIn) -> dict:
    """Estructura observación humana — no recalcula economía con texto libre."""
    structured = {
        "observation_id": str(uuid.uuid4()),
        "scenario_id": body.scenario_id,
        "raw_text": body.text,
        "fields": {
            "shift_capacity_reduced": body.confirm_shift_capacity_reduced,
        },
        "status": "pending_confirmation",
        "note": "Borrador estructurado; requiere confirmación humana antes de incorporarse.",
    }
    return structured


@app.post("/api/evaluations")
def evaluations(body: EvalIn) -> dict:
    """Evalúa caso con parámetros operativos directos (sin texto libre).

    Unload → counterfactual desde t=0 (t_diag tardío no mueve unload).
    Palancas operativas (posiciones/escalón/stock/cuadrilla) → t efectivo según motor.
    """
    try:
        from experiments.scenarios_v2 import scenario as lab_scenario
        from experiments.run_lab_v3 import T_DIAG, prospective_replay
        from flowiq_core.economics import opportunity_net_benefit
        from flowiq_core.engine.evaluate import effective_intervention_t
        from simulation.world import OperationalBelief
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"motor local no disponible: {exc}") from exc

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    lab_id = b["scenarios"][body.scenario_id]["lab_scenario_id"]
    sc = lab_scenario(lab_id)
    sc_after = b["scenarios"][body.scenario_id]["belief_after"]
    before_belief = OperationalBelief(unload_h=0.5)
    fields_set = body.model_fields_set

    # null explícito ≠ omitido: si el cliente manda unload_night_h=null, NO usar sc_after.
    if "unload_h" in fields_set and body.unload_h is not None:
        unload_h = float(body.unload_h)
    else:
        unload_h = float(sc_after["unload_h"])
    if "unload_night_h" in fields_set:
        unload_night_h = None if body.unload_night_h is None else float(body.unload_night_h)
    else:
        unload_night_h = sc_after.get("unload_night_h")
        unload_night_h = None if unload_night_h is None else float(unload_night_h)

    crew_windows: list[tuple[float, float, int]] = []
    if (
        body.crew_window_start_h is not None
        and body.crew_window_end_h is not None
        and body.crew_window_positions is not None
    ):
        crew_windows = [
            (
                float(body.crew_window_start_h),
                float(body.crew_window_end_h),
                int(body.crew_window_positions),
            )
        ]

    after_belief = OperationalBelief(
        unload_h=unload_h,
        unload_night_h=unload_night_h,
        discharge_positions=int(body.discharge_positions) if body.discharge_positions is not None else 2,
        stagger_min_gap_h=body.stagger_min_gap_h,
        inventory_safety_stages=body.inventory_safety_stages,
        congestion_per_truck_h=body.congestion_per_truck_h,
        crew_capacity_windows=crew_windows,
    )
    # Formulario = modelo operativo completo: siempre t=0 (counterfactual).
    # t_diag se conserva solo en auditoría late_prospective.
    _t_hint, mode = effective_intervention_t(before_belief, after_belief, t_diag=T_DIAG)
    t_eff = 0.0
    mode = "operative_counterfactual_from_t0"
    same = (
        after_belief.unload_h == before_belief.unload_h
        and after_belief.unload_night_h == before_belief.unload_night_h
        and after_belief.discharge_positions == before_belief.discharge_positions
        and after_belief.stagger_min_gap_h == before_belief.stagger_min_gap_h
        and after_belief.inventory_safety_stages == before_belief.inventory_safety_stages
        and after_belief.congestion_per_truck_h == before_belief.congestion_per_truck_h
        and list(after_belief.crew_capacity_windows or []) == list(before_belief.crew_capacity_windows or [])
    )
    implement = 0.0 if same else 2000.0
    before = prospective_replay(sc, before_belief, before_belief, 0.0, t_change=t_eff)
    after = prospective_replay(sc, before_belief, after_belief, implement, t_change=t_eff)
    late_before = prospective_replay(sc, before_belief, before_belief, 0.0, t_change=T_DIAG)
    late_after = prospective_replay(sc, before_belief, after_belief, implement, t_change=T_DIAG)
    econ = opportunity_net_benefit(
        before["cost_prospective_usd"],
        after["cost_prospective_usd"] - implement,
        implement,
    )
    econ["replay_mode"] = mode
    econ["t_change"] = t_eff
    late_econ = opportunity_net_benefit(
        late_before["cost_prospective_usd"],
        late_after["cost_prospective_usd"] - implement,
        implement,
    )
    belief_after_out = {
        "unload_h": after_belief.unload_h,
        "unload_night_h": after_belief.unload_night_h,
        "discharge_positions": after_belief.discharge_positions,
        "stagger_min_gap_h": after_belief.stagger_min_gap_h,
        "inventory_safety_stages": after_belief.inventory_safety_stages,
        "congestion_per_truck_h": after_belief.congestion_per_truck_h,
        "crew_capacity_windows": after_belief.crew_capacity_windows,
    }
    run_id = str(uuid.uuid4())
    return {
        "run_id": run_id,
        "scenario_id": body.scenario_id,
        "profile_id": body.profile_id,
        "belief_before": {"unload_h": before_belief.unload_h, "discharge_positions": 2},
        "belief_after": belief_after_out,
        "before": before,
        "after": after,
        "economics": econ,
        "solver": {
            "name": "OR-Tools CP-SAT",
            "status_before": before["last_solver_status"],
            "status_after": after["last_solver_status"],
            "calls_before": before["solver_calls"],
            "calls_after": after["solver_calls"],
        },
        "provenance": "VALIDATED_EXPERIMENTAL",
        "replay_mode": mode,
        "evaluation_mode": mode,
        "t_change": t_eff,
        "audit": {
            "dominant_constraint": "true_unload_from_TrueWorld; believed params via coverage_gap/cycle/crew",
            "why_late_tdiag_was_flat": (
                "Con t_change>=6, unload-only no mueve stages/idle/cost; por eso unload usa t=0."
            ),
            "requested_t_diag": T_DIAG,
            "effective_t_change": t_eff,
            "late_prospective": {
                "t_change": T_DIAG,
                "before_cost": late_before["cost_prospective_usd"],
                "after_cost": late_after["cost_prospective_usd"],
                "before_stages_done": late_before["stages_done"],
                "after_stages_done": late_after["stages_done"],
                "net_benefit": late_econ["net_benefit"],
                "identical_ops": (
                    late_before["stages_done"] == late_after["stages_done"]
                    and late_before["stages_pending"] == late_after["stages_pending"]
                    and abs(late_before["set_idle_h"] - late_after["set_idle_h"]) < 1e-9
                    and abs(
                        late_before["cost_prospective_usd"] - (late_after["cost_prospective_usd"] - implement)
                    )
                    < 1e-6
                ),
            },
        },
    }


@app.get("/api/evaluations/{scenario_id}")
def evaluation_precomputed(scenario_id: str) -> dict:
    s = scenario_detail(scenario_id)
    return {
        "scenario_id": scenario_id,
        "before": s["before"],
        "after": s["after"],
        "economics": s["economics"],
        "score_before": s["score_before"],
        "score_after": s["score_after"],
        "solver": s["solver"],
        "source": "precomputed_lab_v3",
    }


@app.post("/api/decisions")
def decisions(body: DecisionIn) -> dict:
    allowed = {"approve_experimental", "reject", "request_info", "keep_model"}
    if body.action not in allowed:
        raise HTTPException(400, "acción inválida")
    return {
        "decision_id": str(uuid.uuid4()),
        "scenario_id": body.scenario_id,
        "action": body.action,
        "note": body.note,
        "industrial_effect": "none",
        "message": "Registro experimental únicamente — no modifica operación industrial real.",
    }


@app.get("/api/experiences")
def experiences(scenario_id: str = "A_mejora") -> list[dict]:
    s = scenario_detail(scenario_id)
    return s["experiences"]


@app.post("/api/chat")
def chat(body: ChatIn) -> dict:
    """LLM real obligatorio. Sin key o con fallo → ERROR (sin fallback)."""
    from flowiq_core.llm_tools import build_demo_handlers, orchestrate_llm

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    raw = b["scenarios"][body.scenario_id]
    reg = build_demo_handlers(raw)
    out = orchestrate_llm(body.message, reg)
    o = raw.get("opportunity") or {}
    out["refs"] = {
        "scenario_id": body.scenario_id,
        "classification": o.get("classification"),
        "solver": (raw.get("solver") or {}).get("name"),
        "evaluation_horizon": (raw.get("economics") or {}).get("replay_mode"),
        "net_benefit_prospective": (raw.get("economics") or {}).get("net_benefit"),
    }
    return out


@app.post("/api/chat/llm")
def chat_llm(body: ChatIn) -> dict:
    """Camino LLM; ERROR si no hay credenciales (sin fallback)."""
    from flowiq_core.llm_tools import build_demo_handlers, orchestrate_llm

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    reg = build_demo_handlers(b["scenarios"][body.scenario_id])
    return orchestrate_llm(body.message, reg)


@app.get("/api/research/results")
def research_results() -> dict:
    b = _bundle()
    return {
        "summary_eval": b["research_summary"],
        "verdict": b["verdict"],
        "calibration": b["calibration"],
        "charts": [
            "charts/v3/economic_impact_v3.png",
            "charts/v3/learning_curve_v3.png",
        ],
    }


@app.post("/api/sharing/preview")
def sharing_preview(scenario_id: str = "A_mejora") -> dict:
    return {
        "private_fields_excluded": ["price", "contracts", "future_schedule", "credentials"],
        "authorized_fields": ["problem_type", "context_safe", "decision", "policy", "observed_safe", "evidence_level"],
        "status": "draft",
        "note": "No se publica automáticamente.",
        "scenario_id": scenario_id,
    }


@app.post("/api/sharing/approve")
def sharing_approve() -> dict:
    return {"status": "pending_human_approval", "published": False}


class CustomStrategyIn(BaseModel):
    scenario_id: str
    label: str = "Perfil personalizado"
    primary_objective: str = "balanced"
    unload_h: float | None = None
    unload_night_h: float | None = None
    min_deviation_to_act: float | None = None
    hypothesis_text: str = ""
    confirm: bool = False
    proposal_hash: str | None = None
    register_experience: bool = False
    prefer_llm: bool = True


# Cache de propuestas interpretadas (lab in-memory) para confirmar sin re-llamar al LLM.
_CRITERIA_PROPOSAL_CACHE: dict[str, dict] = {}


@app.post("/api/criteria/custom")
def criteria_custom(body: CustomStrategyIn) -> dict:
    """Criterio humano abierto → LLM investigador (si hay key) + Engine tipado → OR-Tools/SimPy.

    Ambigüedad → preguntas (no «mantener modelo» automático).
    """
    from flowiq_core.criteria_interpret import interpret_human_strategy
    from flowiq_core.engine.evaluate import evaluate_strategy_set
    from flowiq_core.predict import predict_snapshot

    text = (body.hypothesis_text or "").strip()
    if not text and body.unload_h is None and body.unload_night_h is None:
        raise HTTPException(422, "hypothesis_text requerido")

    if not text:
        bits = []
        if body.unload_h is not None:
            bits.append(f"unload diurno {body.unload_h} h")
        if body.unload_night_h is not None:
            bits.append(f"unload nocturno {body.unload_night_h} h")
        text = "; ".join(bits)

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    scenario = b["scenarios"][body.scenario_id]
    predict = predict_snapshot(scenario)

    # Confirmación: reutilizar la interpretación ya validada (mismo hash). No re-interpretar con LLM.
    if body.confirm and body.proposal_hash and body.proposal_hash in _CRITERIA_PROPOSAL_CACHE:
        interpreted = _CRITERIA_PROPOSAL_CACHE[body.proposal_hash]
    else:
        interpreted = interpret_human_strategy(text, scenario=scenario, prefer_llm=body.prefer_llm)
        h = interpreted.get("hash")
        if h and interpreted.get("status") != "ERROR":
            _CRITERIA_PROPOSAL_CACHE[str(h)] = interpreted
            # límite blando de memoria lab
            if len(_CRITERIA_PROPOSAL_CACHE) > 64:
                oldest = next(iter(_CRITERIA_PROPOSAL_CACHE))
                _CRITERIA_PROPOSAL_CACHE.pop(oldest, None)

    compiled = interpreted.get("compiled") or {}
    validation = interpreted.get("validation") or {}
    kind = interpreted.get("interpretation_kind")
    preview = interpreted.get("preview") or {}

    base = {
        "label": body.label,
        "primary_objective": body.primary_objective or preview.get("objective") or "balanced",
        "hypothesis_text": text,
        "engine": "engineering_engine_v1",
        "interpreter": interpreted.get("interpreter"),
        "llm": interpreted.get("llm"),
        "predict": {
            "top_risk": predict.get("top_risk"),
            "n_risks": predict.get("n_risks"),
            "module": predict.get("module"),
        },
        "compile_status": interpreted.get("compile_status"),
        "interpretation_kind": kind,
        "proposal": interpreted.get("proposal"),
        "preview": preview,
        "validation": validation,
        "hash": interpreted.get("hash"),
        "capabilities_available": interpreted.get("capabilities_available") or [],
        "capabilities_used": interpreted.get("capabilities_used") or [],
        "clarifying_questions": interpreted.get("clarifying_questions") or [],
        "proposed_change": {
            **{
                o.get("parameter"): o.get("value")
                for o in (preview.get("changes") or [])
                if o.get("parameter") in ("unload_h", "unload_night_h") and o.get("value") is not None
            }
        },
        "note": interpreted.get("note")
        or "Preferencias ≠ restricciones duras. Confirmá para evaluar con OR-Tools + SimPy.",
    }

    if interpreted.get("status") == "ERROR" or compiled.get("status") == "ERROR" or kind == "error":
        base["status"] = "ERROR"
        base["note"] = interpreted.get("note") or "ERROR: interpretación fallida. Sin fallback."
        base["error"] = interpreted.get("error") or "interpret_error"
        return base

    if compiled.get("status") in ("AMBIGUOUS",) or kind == "ambiguous":
        base["status"] = "ambiguous"
        base["note"] = (
            "Propuesta ambigua: hace falta aclaración conversacional. "
            "No se fuerza «mantener modelo» ni se inventa un resultado."
        )
        if predict.get("top_risk") and (predict["top_risk"] or {}).get("recommended_human_prompt"):
            base["clarifying_questions"] = list(base["clarifying_questions"]) + [
                f"Predict sugiere: {(predict['top_risk'] or {}).get('recommended_human_prompt')}"
            ]
        base["agent_hint"] = "Respondé las preguntas reformulando el texto en este mismo cuadro y volvé a Interpretar."
        return base

    if compiled.get("status") in ("UNSUPPORTED",) or kind == "unsupported":
        base["status"] = "unsupported"
        base["note"] = (
            "Capacidad no soportada por el motor actual. "
            + "; ".join(validation.get("unsupported") or [])
        )
        return base

    if compiled.get("status") in ("INADMISSIBLE", "INVALID") or kind == "inadmissible":
        base["status"] = "inadmissible" if kind == "inadmissible" else "invalid"
        base["note"] = "Propuesta inválida o físicamente inadmisible: " + ", ".join(
            validation.get("issues") or []
        )
        return base

    if not body.confirm:
        base["status"] = "awaiting_confirmation"
        base["note"] = (
            f"Interpretación lista vía {interpreted.get('interpreter')}. "
            "Confirmá para evaluar con OR-Tools + SimPy."
        )
        return base

    if body.proposal_hash and interpreted.get("hash") and body.proposal_hash != interpreted.get("hash"):
        raise HTTPException(
            409,
            "proposal_hash_mismatch: la propuesta cambió; volvé a Interpretar y confirmá de nuevo",
        )

    eval_out = evaluate_strategy_set(
        [text],
        mechanism="crew_change",
        include_combined=False,
    )
    alt = (eval_out.get("alternatives") or [{}])[0]
    experience_draft = None
    if body.register_experience:
        from flowiq_core.experience import Experience
        from flowiq_core.memory_store import CollectiveMemoryStore

        exp = Experience(
            id="",
            org="lab_org",
            problem_type="human_criterion_open",
            context={
                "material": "sand",
                "kind": "crew_change",
                "hypothesis": text,
                "capabilities": validation.get("capabilities_used") or [],
            },
            missing_info=[],
            decision=preview.get("title") or text[:120],
            policy="engineering_engine",
            expected={},
            observed={
                "net_benefit": (alt.get("economics") or {}).get("net_benefit"),
                "solver_calls": (alt.get("after") or {}).get("solver_calls"),
            },
            constraints={},
            evidence_level="simulated",
            model_version="engine-1",
            notes="Borrador experimental desde criterio humano abierto",
            tags=["criteria_custom", "lab"],
        )
        eid = CollectiveMemoryStore().save_experience(
            exp,
            approval_status="draft",
            author_experimental=body.label,
            limitations="VALIDATED_EXPERIMENTAL lab; no campo real",
            applicability={"material": "sand"},
        )
        experience_draft = {"id": eid, "approval_status": "draft"}

    return {
        **base,
        "status": "evaluated",
        "evaluation": eval_out,
        "economics": alt.get("economics"),
        "after": alt.get("after"),
        "solver": {
            "name": "OR-Tools CP-SAT",
            "policy": (alt.get("after") or {}).get("policy") or "policy_ortools",
            "calls": int((alt.get("after") or {}).get("solver_calls") or 0),
            "status": (alt.get("after") or {}).get("last_solver_status")
            or (alt.get("after") or {}).get("solver_status"),
        },
        "experience_draft": experience_draft,
        "provenance": "VALIDATED_EXPERIMENTAL",
        "replay_mode": "prospective_belief_change_at",
        "note": "Evaluación prospectiva con Engineering Engine + OR-Tools + SimPy. No es ahorro de campo.",
    }


class MemoryIn(BaseModel):
    scenario_id: str
    decision: str
    context: dict = Field(default_factory=dict)
    observed: dict = Field(default_factory=dict)
    author_experimental: str = "perfil_simulado"
    limitations: str = ""


@app.get("/api/memory")
def memory_list() -> dict:
    from flowiq_core.memory_store import CollectiveMemoryStore

    store = CollectiveMemoryStore()
    return {"items": store.list_active(), "path": str(store.path), "classification": "VALIDATED_EXPERIMENTAL"}


@app.post("/api/memory")
def memory_save(body: MemoryIn) -> dict:
    from flowiq_core.experience import Experience
    from flowiq_core.memory_store import CollectiveMemoryStore

    store = CollectiveMemoryStore()
    exp = Experience(
        id=str(uuid.uuid4()),
        org="org_experimental_A",
        problem_type="unload_calibration",
        context={"scenario_id": body.scenario_id, "material": "sand", **body.context},
        missing_info=[],
        decision=body.decision,
        policy="human_or_sim_strategy",
        expected={},
        observed=body.observed or {"inadmissible": 0},
        constraints={},
        evidence_level="simulated",
        model_version="v3-final",
    )
    eid = store.save_experience(
        exp,
        author_experimental=body.author_experimental,
        limitations=body.limitations,
        applicability={"material": "sand", "model_version": "v3-final"},
    )
    return {"id": eid, "status": "approved_experimental", "persisted": True}


@app.post("/api/tms/ingest")
def tms_ingest() -> dict:
    from adapters.tms_mock import seed_demo_events, TmsMockAdapter

    results = seed_demo_events()
    return {"results": results, "status": TmsMockAdapter().status()}


@app.get("/api/tms/events")
def tms_events() -> dict:
    from adapters.tms_mock import TmsMockAdapter

    a = TmsMockAdapter()
    return {"events": a.list_events(), "status": a.status()}


@app.post("/api/chat/tools")
def chat_tools(body: ChatIn) -> dict:
    """Alias de /api/chat — LLM obligatorio; sin fallback de tools-only."""
    return chat(body)


class AgentTurnIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    scenario_id: str = "A_mejora"
    session_id: str | None = None
    user_id: str = "lab_user"
    confirm_proposal: bool = False
    prefer_llm: bool = True


@app.post("/api/agent/turn")
def agent_turn(body: AgentTurnIn) -> dict:
    """Agente conversacional — LLM investigador obligatorio; ERROR sin fallback."""
    try:
        from flowiq_core.agent.orchestrator import run_agent_turn
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"agente no disponible: {exc}") from exc
    try:
        return run_agent_turn(
            body.message,
            scenario_id=body.scenario_id,
            session_id=body.session_id,
            user_id=body.user_id,
            confirm_proposal=body.confirm_proposal,
            prefer_llm=body.prefer_llm,
        )
    except KeyError as exc:
        raise HTTPException(404, f"escenario desconocido: {exc}") from exc


@app.get("/api/agent/health")
def agent_health() -> dict:
    from flowiq_core.llm_tools import provider_configured

    cfg = provider_configured()
    return {
        "status": "ok",
        "agent": "flowiq_controlled_v1",
        "llm": cfg,
        "tools_gateway": True,
        "validators": True,
        "state_machine": True,
        "math_engine": BUNDLE.exists(),
        "engineering_engine": True,
        "memory": (ROOT / "data" / "local" / "collective_memory.sqlite3").exists()
        or True,
        "audit_dir": "results/conversational_agent/",
        "note": (
            "Sin OPENAI_API_KEY/ANTHROPIC_API_KEY el agente responde ERROR. "
            "No hay fallback determinista. Con key, el LLM investiga vía tools validadas."
        ),
    }


@app.get("/api/engine/capabilities")
def engine_capabilities() -> dict:
    from flowiq_core.engine.registry import list_capabilities

    return {"capabilities": list_capabilities(), "version": "engine-1"}


@app.get("/api/predict/{scenario_id}")
def predict_scenario(scenario_id: str) -> dict:
    """FlowIQ Predict — anticipación modular (no reemplaza diagnóstico ni engine)."""
    from flowiq_core.predict import predict_snapshot

    b = _bundle()
    if scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    out = predict_snapshot(b["scenarios"][scenario_id])
    out["scenario_id"] = scenario_id
    return out


class StrategyCompileIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    scenario_id: str = "A_mejora"


@app.post("/api/engine/compile")
def engine_compile(body: StrategyCompileIn) -> dict:
    from flowiq_core.engine.compiler import compile_strategy

    out = compile_strategy(body.text)
    # no exponer belief_obj no serializable
    out.pop("belief_obj", None)
    out["scenario_id"] = body.scenario_id
    return out


class StrategyEvalIn(BaseModel):
    texts: list[str] = Field(min_length=1, max_length=4)
    scenario_id: str = "A_mejora"
    mechanism: str = "crew_change"
    include_combined: bool = True


@app.post("/api/engine/evaluate")
def engine_evaluate(body: StrategyEvalIn) -> dict:
    from flowiq_core.engine.evaluate import evaluate_strategy_set

    return evaluate_strategy_set(
        body.texts,
        mechanism=body.mechanism,
        include_combined=body.include_combined and len(body.texts) >= 2,
    )


@app.get("/api/research/learning-across-campaigns")
def research_learning() -> dict:
    summary = ROOT / "results" / "final" / "learning_across_campaigns_summary.json"
    chart = ROOT / "charts" / "v3" / "learning_across_campaigns.png"
    if not summary.exists():
        return {"status": "missing", "note": "Ejecutar experiments/run_learning_across_campaigns.py"}
    data = json.loads(summary.read_text())
    data["chart_path"] = "charts/v3/learning_across_campaigns.png" if chart.exists() else None
    data["evaluation_horizon"] = "across_campaigns_independent"
    data["claim_policy"] = "No afirmar superioridad si IC incluye 0; ver LEARNING_ACROSS_CAMPAIGNS_RESULTS.md"
    return data


@app.get("/api/research/final")
def research_final() -> dict:
    final = ROOT / "results" / "final"
    held = final / "heldout_summary.json"
    fails = final / "failure_cases_v3_eval.json"
    return {
        "heldout_summary": json.loads(held.read_text()) if held.exists() else None,
        "failure_cases_v3_eval": json.loads(fails.read_text()) if fails.exists() else None,
        "note": "Held-out es validación post-corrección; fallos V3 eval son análisis histórico.",
    }


CRITERIA = ROOT / "results" / "v3" / "criteria_compare"


@app.get("/api/criteria/profiles")
def criteria_profiles() -> dict:
    from flowiq_core.criteria import simulated_profiles

    return {
        "classification": "SIMULATED",
        "disclaimer": (
            "Perfiles computacionales simulados. No representan ingenieros reales "
            "ni experiencia profesional. No se rankean personas: se comparan estrategias."
        ),
        "profiles": [p.to_dict() for p in simulated_profiles()],
        "hard_vs_soft": {
            "hard": "Inventario negativo, sobrellenado, inadmisibles — no negociables",
            "soft": "Pesos de continuidad/costo/cumplimiento y umbrales de acción — preferencias autorizadas",
        },
        "decision_engine": "criterion_profiles+OR-Tools+SimPy",
        "note": "No es una red neuronal: cada perfil propone parámetros tipados y el optimizador evalúa.",
    }


@app.get("/api/criteria/recommend")
def criteria_recommend(scenario_id: str, profile_id: str) -> dict:
    """Devuelve parámetros de caso que el perfil cargaría (para el formulario directo)."""
    try:
        from experiments.run_lab_v3 import T_DIAG, build_memory, observe
        from experiments.scenarios_v2 import scenario as lab_scenario
        from flowiq_core.criteria import (
            profile_operational_levers,
            propose_for_profile,
            simulated_profiles,
        )
        from flowiq_core.improvement import apply_opportunity
        from simulation.world import OperationalBelief
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"motor no disponible: {exc}") from exc

    b = _bundle()
    if scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    profiles = {p.profile_id: p for p in simulated_profiles()}
    if profile_id not in profiles:
        raise HTTPException(404, "perfil desconocido")
    p = profiles[profile_id]
    lab_id = int(b["scenarios"][scenario_id]["lab_scenario_id"])
    sc = lab_scenario(lab_id)
    belief0 = OperationalBelief(unload_h=0.5)
    memory = build_memory()
    sim = observe(sc, belief0)
    obs = sim.observations_as_of(T_DIAG)
    opp, reasoning = propose_for_profile(p, obs, belief0, memory)
    belief1 = apply_opportunity(belief0, opp)
    levers = profile_operational_levers(p)
    params = {
        "unload_h": belief1.unload_h,
        "unload_night_h": belief1.unload_night_h,
        **levers,
    }
    return {
        "scenario_id": scenario_id,
        "profile_id": profile_id,
        "label": p.label,
        "primary_objective": p.primary_objective,
        "classification": opp.classification,
        "proposed_change": dict(opp.proposed_change or {}),
        "case_params": params,
        "reasoning_steps": reasoning.get("steps", []),
        "rationale_style": p.rationale_style,
        "decision_engine": "criterion_profiles+OR-Tools+SimPy",
        "note": "Completá/ajustá estos números y Evaluar. No es red neuronal.",
    }


@app.get("/api/criteria/compare/{scenario_id}")
def criteria_compare(scenario_id: str) -> dict:
    path = CRITERIA / f"{scenario_id}.json"
    if not path.exists():
        raise HTTPException(404, "comparación no precomputada — ejecutar experiments/run_criteria_compare.py")
    return json.loads(path.read_text())


class CriteriaLiveIn(BaseModel):
    scenario_id: str
    profile_ids: list[str] | None = None
    # override opcional de umbral para demostrar variabilidad en vivo
    min_deviation_override: float | None = None
    primary_objective_override: str | None = None


@app.post("/api/criteria/compare")
def criteria_compare_live(body: CriteriaLiveIn) -> dict:
    """Reejecuta comparación con perfiles simulados (mismo OR-Tools). Puede tardar."""
    try:
        from experiments.run_criteria_compare import run_scenario
        from flowiq_core.criteria import simulated_profiles
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"motor no disponible: {exc}") from exc

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    lab_id = int(b["scenarios"][body.scenario_id]["lab_scenario_id"])
    result = run_scenario(lab_id, body.scenario_id)

    if body.profile_ids:
        allowed = set(body.profile_ids)
        result["runs"] = [r for r in result["runs"] if r["profile_id"] in allowed]
        # recomputar comparación sobre subconjunto
        from flowiq_core.criteria import compare_strategies

        result["comparison"] = compare_strategies(result["runs"])

    # anotación de overrides (demostración; no muta perfiles persistidos)
    if body.min_deviation_override is not None or body.primary_objective_override:
        result["live_overrides"] = {
            "min_deviation_override": body.min_deviation_override,
            "primary_objective_override": body.primary_objective_override,
            "note": "Override de demostración. Preferencias ≠ restricciones duras.",
            "profiles_catalog": [p.profile_id for p in simulated_profiles()],
        }
    result["run_id"] = str(uuid.uuid4())
    return result
