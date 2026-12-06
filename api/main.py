"""API FlowIQ V3 — contratos para la pantalla única.

Cálculos deterministas; el LLM (si hay) solo orquesta herramientas de lectura.
Sin LLM el modo determinista sigue operativo.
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

app = FastAPI(title="FlowIQ V3", version="3.0.0")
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


@app.get("/api/health")
def health() -> dict:
    from flowiq_core.llm_tools import provider_configured

    return {
        "status": "ok",
        "engine": "v3-final",
        "optimizer": "OR-Tools CP-SAT",
        "llm_required": False,
        "llm_provider": provider_configured(),
        "bundle": BUNDLE.exists(),
        "memory": "sqlite_local",
    }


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
    return b["scenarios"][scenario_id]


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
    """Evalúa modificación con el mismo optimizador (local). Puede tardar unos segundos."""
    try:
        from experiments.scenarios_v2 import scenario as lab_scenario
        from experiments.run_lab_v3 import replay
        from flowiq_core.economics import opportunity_net_benefit
        from simulation.world import OperationalBelief
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(503, f"motor local no disponible: {exc}") from exc

    b = _bundle()
    if body.scenario_id not in b["scenarios"]:
        raise HTTPException(404, "escenario desconocido")
    lab_id = b["scenarios"][body.scenario_id]["lab_scenario_id"]
    sc = lab_scenario(lab_id)
    before_belief = OperationalBelief(unload_h=0.5)
    after_belief = OperationalBelief(
        unload_h=body.unload_h if body.unload_h is not None else b["scenarios"][body.scenario_id]["belief_after"]["unload_h"],
        unload_night_h=(
            body.unload_night_h
            if body.unload_night_h is not None
            else b["scenarios"][body.scenario_id]["belief_after"].get("unload_night_h")
        ),
    )
    before = replay(sc, before_belief, 0.0)
    after = replay(sc, after_belief, 2000.0)
    econ = opportunity_net_benefit(
        before["cost_with_pending_usd"],
        after["cost_with_pending_usd"] - 2000.0,
        2000.0,
    )
    run_id = str(uuid.uuid4())
    return {
        "run_id": run_id,
        "scenario_id": body.scenario_id,
        "belief_before": {"unload_h": before_belief.unload_h},
        "belief_after": {
            "unload_h": after_belief.unload_h,
            "unload_night_h": after_belief.unload_night_h,
        },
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
    """Modo determinista sin LLM: responde con evidencia del escenario activo."""
    s = scenario_detail(body.scenario_id)
    q = body.message.lower()
    o = s["opportunity"]
    tools_used = []

    def cite(*parts: str) -> str:
        return " ".join(parts)

    if any(k in q for k in ("detect", "ocurr", "oportun", "desvi")):
        tools_used.append("get_observed_deviations")
        ans = cite(
            f"Desviación observada: {o.get('deviation')}.",
            f"Clasificación: {o.get('classification')}.",
            f"Hipótesis: {', '.join(o.get('hypotheses') or [])}.",
            f"Razones: {'; '.join(o.get('reasons') or [])}.",
        )
    elif any(k in q for k in ("dato", "fuente", "proceden", "adjunto")):
        tools_used.append("get_source_status")
        cal = _bundle()["calibration"]
        ans = cite(
            f"Adjunto IV REAL_PUBLIC (sha {cal['sha256'][:12]}…).",
            f"Mediana arena/etapa DERIVED: {cal['arena_p50_tn_per_stage']:.3f} t.",
            "Eventos TMS del escenario: SIMULATED.",
            "Limitación: el Adjunto IV no trae tiempos de descarga.",
        )
    elif any(k in q for k in ("aplica", "incomp", "experienc")):
        tools_used.append("check_applicability")
        bits = [f"{e['id']}: {'aplicable' if e['applicable'] else 'rechazada'} ({e['reason']})" for e in s["experiences"]]
        ans = "; ".join(bits)
    elif any(k in q for k in ("mejor", "costo", "econ", "beneficio")):
        tools_used.append("get_validation_result")
        e = s["economics"]
        ans = cite(
            f"Costo original {e['cost_original']:.0f} USD hip.",
            f"Alternativa {e['cost_alternative']:.0f}.",
            f"Neto {e['net_benefit']:.0f} (ASSUMPTION de tarifas).",
            f"Solver: {s['solver']['last_status_after']} en {s['solver']['calls_after']} llamadas.",
        )
    elif any(k in q for k in ("falta", "confirm", "humano", "información")):
        tools_used.append("get_missing_information")
        miss = o.get("missing_info") or []
        ans = (
            "Falta confirmar si en cambio de turno se reducen posiciones de descarga."
            if not miss
            else f"Información faltante: {', '.join(miss)}."
        )
    elif any(k in q for k in ("mantener", "no cambiar", "abst")):
        tools_used.append("get_opportunity_details")
        ans = cite(
            f"Estado: {o.get('classification')}.",
            "Si classification es none/adequate, se recomienda mantener el modelo.",
            "Aprobar experimental ≠ cambiar producción.",
        )
    else:
        tools_used.append("get_operational_context")
        ans = cite(
            "Preguntá por desviación, fuentes, aplicabilidad, economía o información faltante.",
            f"Escenario activo: {body.scenario_id} ({s['family']}).",
        )
    return {
        "mode": "deterministic",
        "tools_used": tools_used,
        "answer": ans,
        "refs": {
            "scenario_id": body.scenario_id,
            "classification": o.get("classification"),
            "solver": s["solver"]["name"],
        },
    }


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


@app.post("/api/criteria/custom")
def criteria_custom(body: CustomStrategyIn) -> dict:
    """Estrategia humana abierta → esquema permitido → evaluación con mismo OR-Tools."""
    if not body.confirm:
        understood = {
            "label": body.label,
            "primary_objective": body.primary_objective,
            "proposed_change": {
                k: v
                for k, v in {
                    "unload_h": body.unload_h,
                    "unload_night_h": body.unload_night_h,
                }.items()
                if v is not None
            },
            "hypothesis_text": body.hypothesis_text,
            "status": "awaiting_confirmation",
            "note": "Confirmá para evaluar. Preferencias ≠ restricciones duras.",
        }
        if not understood["proposed_change"] and body.hypothesis_text:
            # intentar mapear frases simples
            t = body.hypothesis_text.lower()
            if "noche" in t or "turno" in t:
                understood["proposed_change"] = {"unload_h": 0.5, "unload_night_h": 1.2, "reason": "human_shift"}
                understood["parsed_from_text"] = True
            elif "mantener" in t or "no cambiar" in t:
                understood["proposed_change"] = {}
                understood["parsed_from_text"] = True
            else:
                understood["status"] = "unsupported_or_ambiguous"
                understood["note"] = (
                    "No se pudo mapear la hipótesis a una modificación soportada "
                    "(unload_h / unload_night_h). No se inventará un resultado."
                )
        return understood

    change = {
        k: v
        for k, v in {"unload_h": body.unload_h, "unload_night_h": body.unload_night_h}.items()
        if v is not None
    }
    if not change and body.hypothesis_text:
        t = body.hypothesis_text.lower()
        if "noche" in t or "turno" in t:
            change = {"unload_h": 0.5, "unload_night_h": 1.2}
        elif "mantener" in t:
            change = {}
        else:
            raise HTTPException(422, "estrategia no soportada por el simulador actual")

    # reutilizar evaluación live
    return evaluations(
        EvalIn(
            scenario_id=body.scenario_id,
            unload_h=change.get("unload_h"),
            unload_night_h=change.get("unload_night_h"),
        )
    )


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
    from flowiq_core.llm_tools import build_demo_handlers, orchestrate_deterministic, provider_configured

    s = scenario_detail(body.scenario_id)
    reg = build_demo_handlers(s)
    out = orchestrate_deterministic(body.message, reg)
    out["provider"] = provider_configured()
    out["note"] = (
        "Sin API key: herramientas deterministas. "
        "Con key de servidor se puede enchufar un LLM; los costos siguen siendo del motor."
    )
    return out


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
