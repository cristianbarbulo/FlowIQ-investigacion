"""Motor de mejora continua — detecta supuestos operativos, no elige políticas de despacho.

El LLM no escribe aquí. Solo reglas deterministas + experiencias.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from flowiq_core.experience import Experience, ExperienceMemory, applicability
from simulation.world import ObservationLog, OperationalBelief


@dataclass
class Opportunity:
    problem: str
    parameter: str
    source: str
    deviation: float
    hypotheses: list[str]
    related_experiences: list[str]
    context_diffs: list[str]
    missing_info: list[str]
    proposed_change: dict[str, Any]
    uncertainty: str
    impact_estimate_usd: float
    implement_cost_usd: float
    validation_state: str
    applicability: str
    classification: str  # backed | candidate | insufficient | incompatible | adequate | none
    score_performance: float = float("nan")
    score_opportunity: float = float("nan")
    score_confidence: float = float("nan")
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _unload_stats(obs: ObservationLog) -> dict:
    ev = obs.unload_events
    if not ev:
        return {"n": 0, "mean": float("nan"), "night_mean": float("nan"), "day_mean": float("nan"), "cong_corr": float("nan")}
    durs = np.array([e["duration_h"] for e in ev], dtype=float)
    hours = np.array([e["t_start"] % 24.0 for e in ev], dtype=float)
    trucks = np.array([e["trucks_at_pad"] for e in ev], dtype=float)
    night = (hours >= 18.0) | (hours < 6.0)
    out = {
        "n": int(len(ev)),
        "mean": float(durs.mean()),
        "std": float(durs.std(ddof=1)) if len(ev) > 1 else 0.0,
        "night_mean": float(durs[night].mean()) if night.any() else float("nan"),
        "day_mean": float(durs[~night].mean()) if (~night).any() else float("nan"),
        "night_n": int(night.sum()),
        "day_n": int((~night).sum()),
        "mean_trucks": float(trucks.mean()),
    }
    if len(ev) >= 5 and trucks.std() > 1e-9:
        out["cong_corr"] = float(np.corrcoef(trucks, durs)[0, 1])
    else:
        out["cong_corr"] = float("nan")
    return out


def diagnose_statistical(obs: ObservationLog, belief: OperationalBelief) -> Opportunity:
    """B — recalibración: si la media observada difiere del creído, proponer la media."""
    st = _unload_stats(obs)
    if st["n"] < 8:
        return Opportunity(
            problem="pocas observaciones de descarga",
            parameter="unload_h",
            source="unload_events",
            deviation=float("nan"),
            hypotheses=["datos_insuficientes"],
            related_experiences=[],
            context_diffs=[],
            missing_info=["mas_descargas"],
            proposed_change={},
            uncertainty="alta",
            impact_estimate_usd=0.0,
            implement_cost_usd=2000.0,
            validation_state="insufficient",
            applicability="n/a",
            classification="insufficient",
            score_confidence=0.2,
            reasons=[f"n={st['n']}"],
        )
    dev = st["mean"] - belief.unload_h
    if abs(dev) < 0.15:  # umbral fijado en desarrollo conceptual; congelado en protocolo
        return Opportunity(
            problem="descarga alineada con el modelo",
            parameter="unload_h",
            source="mean_unload",
            deviation=dev,
            hypotheses=["modelo_adecuado", "ruido"],
            related_experiences=[],
            context_diffs=[],
            missing_info=[],
            proposed_change={},
            uncertainty="baja",
            impact_estimate_usd=0.0,
            implement_cost_usd=0.0,
            validation_state="no_change",
            applicability="ok",
            classification="adequate",
            score_confidence=0.7,
            reasons=[f"mean={st['mean']:.3f}", f"believed={belief.unload_h}"],
        )
    return Opportunity(
        problem="media de descarga distinta al supuesto",
        parameter="unload_h",
        source="mean_unload",
        deviation=dev,
        hypotheses=["unload_mal_calibrado"],
        related_experiences=[],
        context_diffs=[],
        missing_info=[],
        proposed_change={"unload_h": round(st["mean"], 3)},
        uncertainty="media",
        impact_estimate_usd=abs(dev) * 5000.0,
        implement_cost_usd=2000.0,
        validation_state="candidate",
        applicability="global",
        classification="candidate",
        score_opportunity=min(10.0, abs(dev) * 10),
        score_confidence=0.6,
        reasons=[f"mean={st['mean']:.3f}", f"dev={dev:.3f}"],
    )


def diagnose_events(obs: ObservationLog, belief: OperationalBelief) -> Opportunity:
    """C — diagnóstico por patrones (turno / congestión) sin experiencias."""
    st = _unload_stats(obs)
    base = diagnose_statistical(obs, belief)
    if base.classification in ("insufficient",):
        return base
    hyps = list(base.hypotheses)
    change = dict(base.proposed_change)
    classification = base.classification
    reasons = list(base.reasons)
    # patrón nocturno
    if (
        st["n"] >= 10
        and np.isfinite(st["night_mean"])
        and np.isfinite(st["day_mean"])
        and st["night_n"] >= 3
        and st["day_n"] >= 3
        and st["night_mean"] - st["day_mean"] > 0.35
    ):
        hyps = ["shift_effect"]
        # V3: modelo condicional día/noche (no solo escalar nocturno)
        change = {
            "unload_h": round(st["day_mean"], 3),
            "unload_night_h": round(st["night_mean"], 3),
            "reason": "shift",
        }
        classification = "candidate"
        reasons.append(f"night-day={st['night_mean']-st['day_mean']:.3f}")
    elif st["n"] >= 10 and np.isfinite(st["cong_corr"]) and st["cong_corr"] > 0.45:
        hyps = ["congestion_effect"]
        # aproximación: unload ≈ mean observado (el planificador aún es escalar)
        change = {"unload_h": round(st["mean"], 3), "reason": "congestion"}
        classification = "candidate"
        reasons.append(f"cong_corr={st['cong_corr']:.3f}")
    elif classification == "adequate":
        return base
    elif abs(st["mean"] - belief.unload_h) < 0.15:
        classification = "adequate"
        change = {}
    return Opportunity(
        problem=base.problem if classification != "candidate" else "patron_sistematico_descarga",
        parameter="unload_h",
        source="event_patterns",
        deviation=st["mean"] - belief.unload_h if st["n"] else float("nan"),
        hypotheses=hyps,
        related_experiences=[],
        context_diffs=[],
        missing_info=[],
        proposed_change=change,
        uncertainty="media",
        impact_estimate_usd=abs(st["mean"] - belief.unload_h) * 6000.0 if st["n"] else 0.0,
        implement_cost_usd=2000.0 if change else 0.0,
        validation_state="candidate" if change else "no_change",
        applicability="contextual",
        classification=classification if change else ("adequate" if classification == "adequate" else "none"),
        score_opportunity=min(10.0, abs(st["mean"] - belief.unload_h) * 12) if change else 0.0,
        score_confidence=0.65 if change else 0.7,
        reasons=reasons,
    )


def diagnose_structured(
    obs: ObservationLog,
    belief: OperationalBelief,
    memory: ExperienceMemory,
) -> Opportunity:
    """D — igual corpus que E, sin filtro duro de aplicabilidad."""
    base = diagnose_events(obs, belief)
    hits = memory.search_structured(
        {
            "problem_type": "unload_calibration",
            "kind": (base.hypotheses or ["unknown"])[0],
            "duration_h": abs(base.deviation) if np.isfinite(base.deviation) else 0.5,
            "n_active_sets": 3,
        },
        k=5,
    )
    if not hits:
        return base
    # toma la primera sin filtrar
    e = hits[0]
    prop = e.decision  # expected JSON-like unload value stored in decision as "unload_h=..."
    change = dict(base.proposed_change)
    if prop.startswith("unload_h="):
        try:
            change = {"unload_h": float(prop.split("=", 1)[1]), "from_experience": e.id}
        except ValueError:
            pass
    return Opportunity(
        problem=base.problem,
        parameter="unload_h",
        source="structured_memory",
        deviation=base.deviation,
        hypotheses=base.hypotheses + [f"exp:{e.id}"],
        related_experiences=[e.id for e in hits],
        context_diffs=[],
        missing_info=[],
        proposed_change=change if change else base.proposed_change,
        uncertainty="media",
        impact_estimate_usd=base.impact_estimate_usd,
        implement_cost_usd=2000.0 if change else 0.0,
        validation_state="candidate" if change else base.validation_state,
        applicability="unchecked",
        classification="candidate" if change else base.classification,
        score_opportunity=base.score_opportunity,
        score_confidence=0.55,
        reasons=base.reasons + [f"took:{e.id}"],
    )


def diagnose_flowiq(
    obs: ObservationLog,
    belief: OperationalBelief,
    memory: ExperienceMemory,
    current_overrides: dict[str, Any] | None = None,
) -> Opportunity:
    """E — eventos + filtro de aplicabilidad + no modificar si evidencia débil.

    `current_overrides` (opcional, P1): contexto real de la campaña (p. ej. material).
    Con None el comportamiento es idéntico al de V3.
    """
    base = diagnose_events(obs, belief)
    st = _unload_stats(obs)
    current = {
        "material": "sand",
        "duration_h": abs(base.deviation) if np.isfinite(base.deviation) else 0.5,
        "n_active_sets": 3,
        "depot_stock_total": 9999,
        "min_stock_required": 1,
        "pad_storage_t": 400.0,
        "min_pad_storage_t": 0.0,
        "kind": (base.hypotheses or ["unknown"])[0],
        "mean_unload": st.get("mean", belief.unload_h),
        "believed_unload": belief.unload_h,
    }
    if current_overrides:
        current.update(current_overrides)
    hits = memory.search_structured(
        {
            "problem_type": "unload_calibration",
            "kind": current["kind"],
            "duration_h": current["duration_h"],
            "n_active_sets": 3,
        },
        k=8,
    )
    accepted, rejected = [], []
    for e in hits:
        ok, why = applicability(e, current)
        # regla extra: experiencias de unload deben tener mean cercana a la observada o tag compatible
        if ok and "incompatible" not in e.tags and "obsolete" not in e.tags:
            if e.observed.get("inadmissible", 0) > 0:
                rejected.append(f"{e.id}:source_inadmissible")
                continue
            if base.classification == "adequate" and e.decision.startswith("unload_h="):
                rejected.append(f"{e.id}:model_already_adequate")
                continue
            accepted.append(e)
        else:
            rejected.append(f"{e.id}:{why if not ok else 'tagged'}")

    reasons = list(base.reasons) + [f"reject:{r}" for r in rejected] + [f"accept:{e.id}" for e in accepted]

    # Control de falso positivo: si adequate, no cambiar aunque haya experiencias
    if base.classification == "adequate":
        return Opportunity(
            problem="sin oportunidad adicional detectable",
            parameter="unload_h",
            source="flowiq",
            deviation=base.deviation,
            hypotheses=["modelo_adecuado"],
            related_experiences=[e.id for e in hits],
            context_diffs=[],
            missing_info=[],
            proposed_change={},
            uncertainty="baja",
            impact_estimate_usd=0.0,
            implement_cost_usd=0.0,
            validation_state="no_change",
            applicability="ok",
            classification="none",
            score_opportunity=0.0,
            score_confidence=0.75,
            reasons=reasons + ["guard:adequate"],
        )

    # Híbrido: el diagnóstico por eventos (C) es referencia independiente.
    # La memoria complementa; no anula un patrón ya detectado.
    change = dict(base.proposed_change)
    pattern_backed = bool(change) and change.get("reason") in ("shift", "congestion")
    if accepted:
        e = accepted[0]
        parsed: dict = {}
        for part in e.decision.split(";"):
            part = part.strip()
            if part.startswith("unload_h="):
                try:
                    parsed["unload_h"] = float(part.split("=", 1)[1])
                except ValueError:
                    pass
            elif part.startswith("unload_night_h="):
                try:
                    parsed["unload_night_h"] = float(part.split("=", 1)[1])
                except ValueError:
                    pass
        if parsed:
            # Enriquecer sin borrar patrón día/noche si la experiencia lo trae
            if pattern_backed and "unload_night_h" in change and "unload_night_h" not in parsed:
                parsed = {**change, **{k: v for k, v in parsed.items() if k == "unload_h"}, "from_experience": e.id}
            else:
                parsed = {**change, **parsed, "from_experience": e.id}
            change = parsed
            reasons.append(f"selected:{e.id}")

    if not change:
        return Opportunity(
            problem=base.problem,
            parameter="unload_h",
            source="flowiq",
            deviation=base.deviation,
            hypotheses=base.hypotheses,
            related_experiences=[e.id for e in hits],
            context_diffs=[],
            missing_info=base.missing_info,
            proposed_change={},
            uncertainty=base.uncertainty,
            impact_estimate_usd=0.0,
            implement_cost_usd=0.0,
            validation_state="insufficient",
            applicability="filtered",
            classification="insufficient",
            score_confidence=0.4,
            reasons=reasons + ["hybrid:no_base_change"],
        )

    # Umbral de media solo si NO hay patrón estructural (turno/congestión).
    # Fallo histórico V3: congestión con media≈belief era anulada pese a cong_corr alto.
    if pattern_backed:
        classification = "candidate"
        reasons.append("hybrid:keep_pattern_from_events")
    elif not np.isfinite(base.deviation) or abs(base.deviation) < 0.15:
        change = {}
        classification = "none"
        reasons.append("hybrid:mean_below_threshold")
    else:
        classification = "candidate"

    return Opportunity(
        problem="supuesto de descarga cuestionado",
        parameter="unload_h",
        source="flowiq",
        deviation=base.deviation,
        hypotheses=base.hypotheses,
        related_experiences=[e.id for e in accepted],
        context_diffs=[f"believed={belief.unload_h}"],
        missing_info=[],
        proposed_change=change,
        uncertainty="media",
        impact_estimate_usd=abs(base.deviation) * 7000.0 if change else 0.0,
        implement_cost_usd=2000.0 if change else 0.0,
        validation_state="pending_human" if change else "no_change",
        applicability="validated_context",
        classification=classification if change else "none",
        score_opportunity=min(10.0, abs(base.deviation) * 12) if change else 0.0,
        score_confidence=0.7 if accepted else 0.65,
        reasons=reasons,
    )


def diagnose_oracle(true_mechanism: str, belief: OperationalBelief) -> Opportunity:
    """F — techo experimental; solo evaluador."""
    if true_mechanism == "shift_slow":
        change = {"unload_h": 0.5, "unload_night_h": 1.2, "oracle": True}
        target = 1.2
        classification = "backed"
    else:
        mapping = {
            "congestion": 0.85,
            "crew_change": 0.9,
            "fixed": belief.unload_h,
            "noise": belief.unload_h,
        }
        target = mapping.get(true_mechanism, belief.unload_h)
        if abs(target - belief.unload_h) < 0.05:
            change = {}
            classification = "adequate"
        else:
            change = {"unload_h": target, "oracle": True}
            classification = "backed"
    return Opportunity(
        problem="oracle",
        parameter="unload_h",
        source="true_world",
        deviation=target - belief.unload_h,
        hypotheses=[true_mechanism],
        related_experiences=[],
        context_diffs=[],
        missing_info=[],
        proposed_change=change,
        uncertainty="none",
        impact_estimate_usd=0.0,
        implement_cost_usd=2000.0 if change else 0.0,
        validation_state="oracle",
        applicability="oracle",
        classification=classification,
        score_confidence=1.0,
        reasons=["oracle"],
    )


def apply_opportunity(belief: OperationalBelief, opp: Opportunity) -> OperationalBelief:
    b = OperationalBelief(**{k: getattr(belief, k) for k in belief.__dataclass_fields__})
    changed = False
    if opp.proposed_change.get("unload_h") is not None:
        b.unload_h = float(opp.proposed_change["unload_h"])
        changed = True
    if "unload_night_h" in opp.proposed_change:
        val = opp.proposed_change["unload_night_h"]
        b.unload_night_h = None if val is None else float(val)
        changed = True
    if changed:
        b.notes = f"updated:{opp.source}"
    return b
