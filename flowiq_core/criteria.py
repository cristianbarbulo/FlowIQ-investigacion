"""Diversidad de criterio humano — perfiles SIMULADOS + comparación objetiva.

No atribuye identidad ni experiencia profesional real.
No rankea ingenieros: compara estrategias contextualizadas.
Preferencias ≠ restricciones físicas/legales/seguridad.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

import numpy as np

from flowiq_core.experience import Experience, ExperienceMemory, applicability
from flowiq_core.improvement import (
    Opportunity,
    apply_opportunity,
    diagnose_events,
    diagnose_flowiq,
    diagnose_statistical,
)
from simulation.world import ObservationLog, OperationalBelief

ObjectiveKey = Literal["continuity", "cost", "compliance", "balanced"]


@dataclass
class HardConstraints:
    """Restricciones no negociables — no son preferencias."""

    forbid_negative_inventory: bool = True
    forbid_overfill_pad: bool = True
    max_inadmissible: int = 0
    require_mass_balance: bool = True
    notes: str = "Físicas/seguridad de laboratorio; no configurables por preferencia"


@dataclass
class CriterionProfile:
    """Perfil computacional simulado de criterio operativo."""

    profile_id: str
    label: str
    classification: str = "SIMULATED"
    disclaimer: str = (
        "Perfil computacional simulado. No representa un ingeniero real ni experiencia profesional."
    )
    primary_objective: ObjectiveKey = "balanced"
    # preferencias autorizadas (soft)
    weight_continuity: float = 0.35
    weight_cost: float = 0.30
    weight_compliance: float = 0.15
    # umbrales de decisión
    min_deviation_to_act: float = 0.15
    prefer_abstention_when_uncertain: bool = True
    allow_night_model: bool = True
    use_memory: bool = True
    use_applicability_filter: bool = True
    hypothesis_bias: str = "auto"  # auto | mean | shift | congestion | none
    rationale_style: str = ""
    hard: HardConstraints = field(default_factory=HardConstraints)

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


def profile_operational_levers(profile: CriterionProfile) -> dict[str, Any]:
    """Palancas operativas tipadas según el objetivo del perfil (datos directos).

    Complementan unload día/noche: sin esto, varios perfiles colapsan al mismo
    costo cuando solo cambia el sesgo de unload bajo el mismo night model.
    """
    if profile.profile_id == "sim_continuity":
        return {
            "discharge_positions": 2,
            "stagger_min_gap_h": None,
            "inventory_safety_stages": 1.0,
            "congestion_per_truck_h": None,
            "crew_window_start_h": 24.0,
            "crew_window_end_h": 28.0,
            "crew_window_positions": 1,
        }
    if profile.profile_id == "sim_cost":
        return {
            "discharge_positions": 2,
            "stagger_min_gap_h": 0.75,
            "inventory_safety_stages": None,
            "congestion_per_truck_h": 0.15,
            "crew_window_start_h": None,
            "crew_window_end_h": None,
            "crew_window_positions": None,
        }
    if profile.profile_id == "sim_conservative":
        return {
            "discharge_positions": 2,
            "stagger_min_gap_h": None,
            "inventory_safety_stages": None,
            "congestion_per_truck_h": None,
            "crew_window_start_h": None,
            "crew_window_end_h": None,
            "crew_window_positions": None,
        }
    # explorer
    return {
        "discharge_positions": 3,
        "stagger_min_gap_h": 0.25,
        "inventory_safety_stages": 2.0,
        "congestion_per_truck_h": 0.25,
        "crew_window_start_h": 24.0,
        "crew_window_end_h": 28.0,
        "crew_window_positions": 1,
    }


def belief_from_profile_case(
    base: OperationalBelief,
    unload_h: float,
    unload_night_h: float | None,
    levers: dict[str, Any],
) -> OperationalBelief:
    crew = []
    if (
        levers.get("crew_window_start_h") is not None
        and levers.get("crew_window_end_h") is not None
        and levers.get("crew_window_positions") is not None
    ):
        crew = [
            (
                float(levers["crew_window_start_h"]),
                float(levers["crew_window_end_h"]),
                int(levers["crew_window_positions"]),
            )
        ]
    return OperationalBelief(
        unload_h=float(unload_h),
        unload_night_h=None if unload_night_h is None else float(unload_night_h),
        discharge_positions=int(levers.get("discharge_positions") or base.discharge_positions or 2),
        stagger_min_gap_h=levers.get("stagger_min_gap_h"),
        inventory_safety_stages=levers.get("inventory_safety_stages"),
        congestion_per_truck_h=levers.get("congestion_per_truck_h"),
        crew_capacity_windows=crew,
        notes=base.notes,
    )


def simulated_profiles() -> list[CriterionProfile]:
    """Tres perfiles simulados con criterios distintos sobre el mismo problema."""
    return [
        CriterionProfile(
            profile_id="sim_continuity",
            label="Perfil-Sim Continuidad",
            primary_objective="continuity",
            weight_continuity=0.55,
            weight_cost=0.20,
            weight_compliance=0.15,
            min_deviation_to_act=0.10,
            prefer_abstention_when_uncertain=False,
            allow_night_model=True,
            use_memory=True,
            use_applicability_filter=True,
            hypothesis_bias="shift",
            rationale_style="Prioriza evitar idle de set; acepta costo de transporte si reduce interrupciones logísticas.",
        ),
        CriterionProfile(
            profile_id="sim_cost",
            label="Perfil-Sim Costo",
            primary_objective="cost",
            weight_continuity=0.20,
            weight_cost=0.55,
            weight_compliance=0.15,
            min_deviation_to_act=0.25,
            prefer_abstention_when_uncertain=True,
            allow_night_model=False,
            use_memory=True,
            use_applicability_filter=True,
            hypothesis_bias="mean",
            rationale_style="Prioriza costo total con pendiente; solo cambia el modelo si la desviación es fuerte.",
        ),
        CriterionProfile(
            profile_id="sim_conservative",
            label="Perfil-Sim Conservador",
            primary_objective="compliance",
            weight_continuity=0.25,
            weight_cost=0.25,
            weight_compliance=0.35,
            min_deviation_to_act=0.40,
            prefer_abstention_when_uncertain=True,
            allow_night_model=False,
            use_memory=False,
            use_applicability_filter=True,
            hypothesis_bias="none",
            rationale_style="Prefiere mantener el modelo vigente salvo evidencia fuerte; no usa memoria.",
        ),
        CriterionProfile(
            profile_id="sim_explorer",
            label="Perfil-Sim Explorador",
            primary_objective="balanced",
            weight_continuity=0.35,
            weight_cost=0.30,
            weight_compliance=0.15,
            min_deviation_to_act=0.12,
            prefer_abstention_when_uncertain=False,
            allow_night_model=True,
            use_memory=True,
            use_applicability_filter=False,  # deliberadamente sin filtro — para contrastar
            hypothesis_bias="auto",
            rationale_style="Explora agresivamente alternativas; puede aceptar experiencias dudosas (sin filtro duro).",
        ),
    ]


def propose_for_profile(
    profile: CriterionProfile,
    obs: ObservationLog,
    belief: OperationalBelief,
    memory: ExperienceMemory,
) -> tuple[Opportunity, dict[str, Any]]:
    """Genera propuesta según el criterio del perfil. Registra razonamiento."""
    reasoning: dict[str, Any] = {
        "profile_id": profile.profile_id,
        "shared_inputs": {
            "n_unload_events": len(obs.unload_events),
            "belief_unload_h": belief.unload_h,
            "belief_unload_night_h": belief.unload_night_h,
            "note": "Misma observación y mismo belief inicial para todos los perfiles.",
        },
        "criterion": {
            "primary_objective": profile.primary_objective,
            "weights": {
                "continuity": profile.weight_continuity,
                "cost": profile.weight_cost,
                "compliance": profile.weight_compliance,
            },
            "min_deviation_to_act": profile.min_deviation_to_act,
            "hypothesis_bias": profile.hypothesis_bias,
            "use_memory": profile.use_memory,
            "use_applicability_filter": profile.use_applicability_filter,
            "allow_night_model": profile.allow_night_model,
        },
        "hard_constraints": asdict(profile.hard),
        "steps": [],
    }

    # base según bias
    if profile.hypothesis_bias == "none":
        opp = diagnose_statistical(obs, belief)
        opp.proposed_change = {}
        opp.classification = "none"
        reasoning["steps"].append("Sesgo none → no proponer cambio salvo forzado por desviación extrema.")
    elif profile.use_memory and profile.use_applicability_filter:
        opp = diagnose_flowiq(obs, belief, memory)
        reasoning["steps"].append("Usó FlowIQ (eventos + memoria + filtro de aplicabilidad).")
    elif profile.use_memory and not profile.use_applicability_filter:
        from flowiq_core.improvement import diagnose_structured

        opp = diagnose_structured(obs, belief, memory)
        reasoning["steps"].append("Usó memoria estructurada SIN filtro duro de aplicabilidad.")
    else:
        opp = diagnose_events(obs, belief)
        reasoning["steps"].append("Usó diagnóstico por eventos sin memoria.")

    # aplicar sesgo de hipótesis
    if profile.hypothesis_bias == "shift" and profile.allow_night_model:
        ev = diagnose_events(obs, belief)
        if ev.proposed_change.get("unload_night_h") is not None:
            opp = ev
            reasoning["steps"].append("Sesgo shift → priorizó modelo día/noche si hay patrón.")
    elif profile.hypothesis_bias == "mean":
        st = diagnose_statistical(obs, belief)
        if st.proposed_change:
            # escalar medio, sin night
            change = {"unload_h": st.proposed_change["unload_h"], "reason": "mean_bias"}
            opp.proposed_change = change
            opp.classification = "candidate"
            reasoning["steps"].append("Sesgo mean → unload escalar = media observada.")

    # umbral de acción por perfil
    dev = opp.deviation if opp.deviation == opp.deviation else 0.0
    if abs(dev) < profile.min_deviation_to_act and opp.proposed_change:
        if profile.prefer_abstention_when_uncertain:
            opp.proposed_change = {}
            opp.classification = "none"
            opp.implement_cost_usd = 0.0
            reasoning["steps"].append(
                f"Abstención: |desviación|={abs(dev):.3f} < umbral {profile.min_deviation_to_act}."
            )
        else:
            reasoning["steps"].append(
                f"Actúa pese a desviación moderada (|d|={abs(dev):.3f}) por objetivo {profile.primary_objective}."
            )

    if not profile.allow_night_model and "unload_night_h" in opp.proposed_change:
        # convertir a escalar nocturno conservador
        night = opp.proposed_change.pop("unload_night_h")
        opp.proposed_change["unload_h"] = float(night)
        opp.proposed_change["reason"] = "night_collapsed_to_scalar"
        reasoning["steps"].append("Perfil no permite modelo noche → colapsó a unload escalar = night.")

    reasoning["proposed_strategy"] = dict(opp.proposed_change)
    reasoning["classification"] = opp.classification
    reasoning["hypotheses"] = list(opp.hypotheses)
    reasoning["rationale_style"] = profile.rationale_style
    return opp, reasoning


def score_strategy(
    metrics: dict[str, Any],
    profile: CriterionProfile,
    ref_cost: float | None = None,
) -> dict[str, Any]:
    """Normaliza resultados según el objetivo del perfil (sin rankear personas)."""
    stages_done = float(metrics.get("stages_done", 0))
    stages_pending = float(metrics.get("stages_pending", 0))
    target = stages_done + stages_pending
    compliance = stages_done / target if target > 0 else 0.0
    idle = float(metrics.get("set_idle_h", 0))
    horizon = float(metrics.get("horizon_h", 72.0))
    continuity = max(0.0, 1.0 - idle / max(horizon, 1.0))
    cost = float(metrics.get("cost_prospective_usd", metrics.get("cost_with_pending_usd", 0)))
    if ref_cost and ref_cost > 0:
        cost_score = max(0.0, min(1.0, 2.0 - cost / ref_cost))
    else:
        cost_score = 0.5
    inad = int(metrics.get("inadmissible", 0))
    constraints_ok = inad <= profile.hard.max_inadmissible

    # utilidad según pesos del perfil
    util = (
        profile.weight_continuity * continuity
        + profile.weight_cost * cost_score
        + profile.weight_compliance * compliance
    )
    if not constraints_ok:
        util = -1.0  # inadmisible: no compite por preferencia

    return {
        "utility_under_profile": round(util, 4),
        "continuity": round(continuity, 4),
        "cost_score": round(cost_score, 4),
        "compliance": round(compliance, 4),
        "constraints_ok": constraints_ok,
        "inadmissible": inad,
        "primary_objective": profile.primary_objective,
        "note": "Utilidad contextual del perfil — no es ranking de ingenieros.",
    }


def compare_strategies(
    runs: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compara estrategias objetivamente. Detecta si una posterior supera a la mejor conocida."""
    def _cost(r: dict[str, Any]) -> float:
        m = r["metrics"]
        return float(m.get("cost_prospective_usd", m.get("cost_with_pending_usd", 0)))

    admissible = [r for r in runs if r.get("score", {}).get("constraints_ok", True)]
    by_cost = sorted(admissible, key=_cost)
    by_idle = sorted(admissible, key=lambda r: r["metrics"]["set_idle_h"])
    by_pending = sorted(admissible, key=lambda r: r["metrics"]["stages_pending"])

    best_known_cost = by_cost[0] if by_cost else None
    # ¿alguna estrategia con objetivo continuidad gana en idle aunque pierda en costo?
    tradeoffs = []
    if by_cost and by_idle and by_cost[0]["profile_id"] != by_idle[0]["profile_id"]:
        tradeoffs.append(
            {
                "type": "objective_conflict",
                "best_cost_profile": by_cost[0]["profile_id"],
                "best_continuity_profile": by_idle[0]["profile_id"],
                "message": (
                    "No hay una única estrategia superior: una minimiza costo y otra minimiza idle. "
                    "La elección depende del objetivo autorizado."
                ),
            }
        )

    # conocimiento nuevo / negativo
    knowledge = []
    for r in runs:
        if r["opportunity"].get("classification") in ("none", "adequate", "insufficient"):
            knowledge.append(
                {
                    "profile_id": r["profile_id"],
                    "kind": "negative_or_abstention",
                    "summary": "No propuso cambio o evidencia insuficiente — experiencia negativa/abstención útil.",
                }
            )
        elif r["opportunity"].get("proposed_change"):
            knowledge.append(
                {
                    "profile_id": r["profile_id"],
                    "kind": "positive_candidate",
                    "summary": f"Propuso {r['opportunity']['proposed_change']}",
                    "applicability_conditions": r.get("applicability_conditions", {}),
                    "stops_being_applicable_when": r.get("stops_being_applicable_when", []),
                }
            )

    recommend_investigate = None
    if by_cost:
        recommend_investigate = {
            "profile_id": by_cost[0]["profile_id"],
            "reason": "Menor costo con pendiente entre estrategias admisibles (laboratorio).",
            "cost_with_pending_usd": by_cost[0]["metrics"].get("cost_with_pending_usd"),
            "cost_prospective_usd": _cost(by_cost[0]),
            "can_be_superseded": True,
            "note": "Una estrategia posterior puede superar a esta si la evidencia lo demuestra.",
        }

    collective_memory_delta = []
    for r in runs:
        collective_memory_delta.append(
            {
                "experience_draft_id": f"exp_{r['profile_id']}",
                "profile_id": r["profile_id"],
                "decision": r["opportunity"].get("proposed_change") or "keep_model",
                "outcome_cost": _cost(r),
                "constraints_ok": r["score"]["constraints_ok"],
                "evidence_level": "simulated",
                "version_tag": "collective_v3_criteria",
            }
        )

    return {
        "shared_information": runs[0]["reasoning"]["shared_inputs"] if runs else {},
        "n_profiles": len(runs),
        "best_by_cost": best_known_cost["profile_id"] if best_known_cost else None,
        "best_by_continuity": by_idle[0]["profile_id"] if by_idle else None,
        "best_by_pending_work": by_pending[0]["profile_id"] if by_pending else None,
        "tradeoffs": tradeoffs,
        "recommend_investigate": recommend_investigate,
        "knowledge_from_each": knowledge,
        "collective_memory_candidates": collective_memory_delta,
        "supersession_policy": (
            "El conocimiento colectivo es versionado. Una estrategia nueva evaluada con el mismo "
            "optimizador puede reemplazar a la mejor conocida si mejora el objetivo autorizado "
            "sin violar restricciones duras — incluso cuestionando experiencias anteriores."
        ),
        "no_engineer_ranking": True,
    }
