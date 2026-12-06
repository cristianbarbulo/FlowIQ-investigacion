"""Anticipación de riesgos operativos antes de que la desviación esté plena.

Capa modular: consume señales ya disponibles (eventos, belief, oportunidad, memoria)
y emite riesgos accionables. No accede a TrueWorld oculto ni inventa economía.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class PredictedRisk:
    risk_id: str
    family: str
    severity: str  # low | medium | high
    horizon_h: float
    signal: str
    evidence: list[str] = field(default_factory=list)
    suggested_capabilities: list[str] = field(default_factory=list)
    recommended_human_prompt: str = ""
    actionable: bool = True
    classification: str = "PREDICTIVE_HYPOTHESIS"  # no es hecho validado

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _f(x: Any, default: float = 0.0) -> float:
    try:
        v = float(x)
        if v != v:  # NaN
            return default
        return v
    except (TypeError, ValueError):
        return default


def anticipate_risks(
    *,
    scenario: dict[str, Any] | None = None,
    belief: dict[str, Any] | None = None,
    opportunity: dict[str, Any] | None = None,
    unload_events: list[dict] | None = None,
    experiences: list[dict] | None = None,
    n_events: int | None = None,
) -> list[PredictedRisk]:
    """Detecta riesgos emergentes con reglas transparentes + contexto del escenario."""
    sc = scenario or {}
    opp = opportunity or sc.get("opportunity") or {}
    bel = belief or sc.get("belief_before") or {}
    ev = unload_events if unload_events is not None else (sc.get("unload_events_sample") or [])
    exps = experiences if experiences is not None else (sc.get("experiences") or [])
    n = int(n_events if n_events is not None else sc.get("n_unload_events_as_of_tdiag") or len(ev) or 0)

    risks: list[PredictedRisk] = []
    deviation = _f(opp.get("deviation"), 0.0)
    uncertainty = str(opp.get("uncertainty") or "media")
    hyps = [str(h) for h in (opp.get("hypotheses") or [])]
    family = str(sc.get("family") or opp.get("parameter") or "unknown")

    # 1) Tendencia de desviación temprana (antes de declarar oportunidad plena)
    if n >= 12 and 0.08 <= abs(deviation) < 0.20:
        risks.append(
            PredictedRisk(
                risk_id="early_unload_drift",
                family="unload_regime",
                severity="medium",
                horizon_h=6.0,
                signal="Deriva temprana del tiempo de descarga respecto del supuesto",
                evidence=[f"n_events={n}", f"deviation={deviation:.3f}", f"uncertainty={uncertainty}"],
                suggested_capabilities=["unload_regime"],
                recommended_human_prompt="Evaluar si conviene ajustar el tiempo de descarga diurno/nocturno antes del próximo pico",
            )
        )
    elif abs(deviation) >= 0.20:
        risks.append(
            PredictedRisk(
                risk_id="material_unload_deviation",
                family="unload_regime",
                severity="high",
                horizon_h=4.0,
                signal="Desviación de descarga ya materializada; riesgo de idle de set si no se actúa",
                evidence=[f"deviation={deviation:.3f}", f"hypotheses={hyps[:3]}"],
                suggested_capabilities=["unload_regime", "crew_availability", "inventory_policy"],
                recommended_human_prompt="Proponer stock preventivo y/o una posición en cambio de cuadrilla si hay congestión",
            )
        )

    # 2) Señal de congestión por ocupación en muestra
    if ev:
        trucks = [_f(e.get("trucks_at_pad"), 0.0) for e in ev]
        durs = [_f(e.get("duration_h"), 0.0) for e in ev]
        mean_trucks = sum(trucks) / max(len(trucks), 1)
        mean_dur = sum(durs) / max(len(durs), 1)
        believed = _f(bel.get("unload_h"), 0.5)
        if mean_trucks >= 2.5 and mean_dur > believed * 1.15:
            risks.append(
                PredictedRisk(
                    risk_id="congestion_buildup",
                    family="congestion_queues",
                    severity="high" if mean_trucks >= 3.5 else "medium",
                    horizon_h=3.0,
                    signal="Acumulación de camiones en pad con descarga más lenta que el supuesto",
                    evidence=[f"mean_trucks={mean_trucks:.2f}", f"mean_dur_h={mean_dur:.3f}", f"belief_unload_h={believed}"],
                    suggested_capabilities=["congestion_queues", "crew_availability"],
                    recommended_human_prompt="Escalonar las llegadas de camiones y revisar posiciones en ventana de cuadrilla",
                )
            )

    # 3) Cambio de turno / cuadrilla (hipótesis shift)
    if any("shift" in h.lower() or "turno" in h.lower() or "cuadrilla" in h.lower() for h in hyps) or family in (
        "wrong_assumption",
        "crew_change",
    ):
        risks.append(
            PredictedRisk(
                risk_id="crew_window_risk",
                family="crew_availability",
                severity="medium",
                horizon_h=8.0,
                signal="Riesgo de capacidad reducida en ventana de cambio de cuadrilla",
                evidence=[f"family={family}", f"hypotheses={hyps[:3]}"],
                suggested_capabilities=["crew_availability", "inventory_policy"],
                recommended_human_prompt="Reducir a una posición durante el cambio de cuadrilla y aumentar stock preventivo",
            )
        )

    # 4) Memoria: experiencias incompatibles frecuentes → riesgo de reutilización incorrecta
    bad = [e for e in exps if e.get("applicable") is False]
    if len(bad) >= 1 and any("water" in str(e.get("material", "")).lower() or "incompat" in str(e.get("reason", "")).lower() for e in bad):
        risks.append(
            PredictedRisk(
                risk_id="memory_misapplication",
                family="collective_memory",
                severity="low",
                horizon_h=24.0,
                signal="Hay experiencias no aplicables (p. ej. material); riesgo de reutilizar mal",
                evidence=[f"rejected_experiences={len(bad)}"],
                suggested_capabilities=["inventory_policy"],
                recommended_human_prompt="Verificar aplicabilidad (material/contexto) antes de reutilizar una experiencia",
                actionable=True,
            )
        )

    # 5) Si no hay señales → riesgo residual bajo (transparencia)
    if not risks:
        risks.append(
            PredictedRisk(
                risk_id="stable_watch",
                family="monitoring",
                severity="low",
                horizon_h=12.0,
                signal="Sin riesgo anticipado fuerte con la evidencia actual",
                evidence=[f"n_events={n}", f"deviation={deviation:.3f}"],
                suggested_capabilities=[],
                recommended_human_prompt="Mantener monitoreo; aportar criterio solo si aparece nueva evidencia",
                actionable=False,
            )
        )

    # Orden: high > medium > low
    order = {"high": 0, "medium": 1, "low": 2}
    risks.sort(key=lambda r: (order.get(r.severity, 9), r.horizon_h))
    return risks


def predict_snapshot(scenario: dict[str, Any]) -> dict[str, Any]:
    risks = anticipate_risks(scenario=scenario)
    top = risks[0] if risks else None
    return {
        "module": "flowiq_predict_v1",
        "note": (
            "Capa modular de anticipación. Hipótesis predictivas ≠ hechos validados. "
            "No reemplaza diagnóstico ni Engineering Engine."
        ),
        "n_risks": len(risks),
        "top_risk": top.to_dict() if top else None,
        "risks": [r.to_dict() for r in risks],
        "feeds": ["collective_memory_filter", "human_criterion", "engineering_engine"],
    }
