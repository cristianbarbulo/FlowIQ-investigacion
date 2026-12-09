"""LogiRise — knowledge system for logistics problems (growth opportunity).

Demo focus (mentor-aligned):
- Stock is abundant; fracture must NEVER stop (already solved by buffers).
- Pain = buying / moving too much sand (logistics of stock, not lack of stock).
- 4 steps: validate problem → connect datasets → similar history → AI proposal.
- Collaborative sharing is OPTIONAL PLUS (best similar result only, no private raw).
- Waze / Maps / Weather are SIMULATED datasets for the hackathon demo.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ROOT / "demo" / "datasets"

PRODUCT = {
    "name": "KnowRise",
    "tagline": "From individual experience to collective intelligence",
    "tagline_es": "De la experiencia individual a la inteligencia colectiva",
    "category": "Gestión del conocimiento operativo",
    "north_star": "Preserve and reuse operator know-how so the set never stops for avoidable logistics mistakes",
    "pitch": (
        "No queremos que la inteligencia artificial reemplace la experiencia del operador. "
        "Queremos que esa experiencia deje de ser individual y se convierta en inteligencia "
        "colectiva: medible, verificable y reutilizable, por el mismo operador y por quienes "
        "vengan después, mejorando las curvas de aprendizaje."
    ),
    "solves": [
        {
            "id": "handoff",
            "title": "Cambio de operador",
            "text": "El turno nuevo hereda decisiones y resultados, no solo chat informal.",
        },
        {
            "id": "fatigue",
            "title": "Fatiga del operador",
            "text": "Avisos y patrones similares reducen depender de memoria bajo presión.",
        },
        {
            "id": "retention",
            "title": "Renuncia o jubilación",
            "text": "La curva de aprendizaje queda en el sistema, no se va con la persona.",
        },
        {
            "id": "shared_growth",
            "title": "Crecimiento compartido",
            "text": "Un acierto documentado eleva a todo el equipo (y, si querés, entre empresas).",
        },
    ],
    "human_line": "Una evolución humana de las decisiones operativas.",
}

EXAMPLE_PROBLEM = {
    "id": "L13-FLOWBACK-REUSE",
    "title": "Reutilización de agua recuperada (flowback)",
    "status": "validated",
    "validated_by": "regulation_pilot_neuquen_press + mentor_water",
    "challenge": "L13",
    "statement": (
        "Desde julio el agua de fractura deja de ser 'gratis de tirar': canon ~USD 230 mil/pozo "
        "(sube en enero) y piloto provincial ≥10% reúso para no perder el descuento. "
        "Hoy ~3% se reusa; el 97% va a sumidero. Hay que decidir a dónde va cada lote "
        "(pad cercano vs disposición) y registrar el destino (Disp. 260/26)."
    ),
    "non_goals": [
        "No reemplazar al ingeniero de agua: la IA propone; el humano acepta o corrige.",
        "No inventar calidad química: el blend máximo es ASSUMPTION hasta confirmación de campo.",
    ],
    "success_metric": {
        "primary": "reuse_pct_vs_available_lot",
        "constraint": "no_frac_stop_risk_ASSUMPTION",
        "regulatory": "traceability_record_per_lot",
        "secondary": ["canon_saved_usd", "haul_km_avoided"],
    },
    "domain": "water_reuse_knowledge",
}


def _load_json(name: str) -> dict[str, Any]:
    path = DATASETS / name
    if not path.exists():
        return {"error": f"missing:{name}", "source": "SIMULATED"}
    return json.loads(path.read_text(encoding="utf-8"))


def adjunto_iv_real() -> dict[str, Any]:
    """Detalle del dataset REAL_PUBLIC que alimenta el motor (arena/etapa)."""
    calib_path = ROOT / "data" / "calibration" / "vm_distributions_v3.json"
    raw_path = ROOT / "data" / "raw" / "adjunto_iv.csv"
    calib: dict[str, Any] = {}
    if calib_path.exists():
        calib = json.loads(calib_path.read_text(encoding="utf-8"))
    arena = calib.get("arena_tn_per_stage") or {}
    stages = calib.get("stages_per_well") or {}
    period = calib.get("period") or {}
    p50 = float(arena.get("p50") or 0)
    return {
        "id": "adjunto_iv",
        "kind": "calibration",
        "label": "Adjunto IV — datos de fractura (Argentina)",
        "source": "REAL_PUBLIC",
        "classification": "REAL_PUBLIC → DERIVED",
        "connected": True,
        "live": False,
        "file_local": "data/raw/adjunto_iv.csv",
        "file_exists": raw_path.exists(),
        "bytes": calib.get("bytes"),
        "sha256": calib.get("sha256"),
        "download_url": calib.get("download_url"),
        "publisher": "datos.energia.gob.ar · Secretaría de Energía",
        "n_total_rows": calib.get("n_total"),
        "n_vaca_muerta_nc": calib.get("n_vaca_muerta_nc"),
        "n_calibration": calib.get("n_calibration"),
        "filter": calib.get("filter"),
        "period": {
            "min": period.get("min_inicio"),
            "max": period.get("max_fin"),
        },
        "metrics_used_in_engine": {
            "sand_per_stage_t_p50": round(p50, 2),
            "sand_per_stage_t_p10": round(float(arena.get("p10") or 0), 2),
            "sand_per_stage_t_p90": round(float(arena.get("p90") or 0), 2),
            "stages_per_well_p50": stages.get("p50"),
            "engine_field": "agua_inyectada_m3 (L13) + sand_per_stage_t (PLUS L17)",
            "how": (
                "L13: agua_inyectada_m3 por pozo REAL_PUBLIC → deriva demanda/lote demo. "
                "PLUS L17: p50 arena/etapa → SimPy/OR-Tools."
            ),
        },
        "fields_in_csv_examples": [
            "agua_inyectada_m3",
            "formacion_productiva",
            "cantidad_fracturas",
            "arena_bombeada_nacional_tn",
            "arena_bombeada_importada_tn",
            "fecha_inicio_fractura",
            "fecha_fin_fractura",
            "empresa_informante",
            "longitud_rama_horizontal_m",
        ],
        "not_in_dataset": [
            "coordenadas GPS de pads (SIMULATED en kit L13)",
            "calidad química / TDS del flowback",
            "costo real de flete y tratamiento (ASSUMPTION)",
            "destino histórico de cada lote (empieza con el registro KnowRise)",
        ],
        "note": (
            f"Dataset público real: {calib.get('n_calibration', '?')} pozos calibrados VM. "
            f"L13 usa agua_inyectada_m3; PLUS L17 usa p50 ≈ {p50:.0f} t arena/etapa."
        ),
    }


def l13_water_dataset() -> dict[str, Any]:
    path = DATASETS / "l13_water_reuse.json"
    if not path.exists():
        return {
            "id": "l13_water_reuse",
            "kind": "water",
            "label": "L13 water reuse kit",
            "source": "MISSING",
            "note": "Falta demo/datasets/l13_water_reuse.json",
        }
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {
        "id": "l13_water_reuse",
        "kind": "water",
        "label": "L13 · pads + flowback + sumideros (kit demo)",
        "source": "MIXED",
        "classification": "REAL_PUBLIC water_m3 + SIMULATED coords + ASSUMPTION lots/tariffs",
        "connected": True,
        "live": False,
        "file_local": "demo/datasets/l13_water_reuse.json",
        "n_calibration": len(raw.get("pads") or []),
        "note": (
            f"{len(raw.get('pads') or [])} pads · {len(raw.get('disposals') or [])} sumideros · "
            f"meta piloto ≥{raw.get('policy_target_reuse_pct', 10)}% · "
            "USA/PARETO analogs REFERENCE."
        ),
        "fields_in_csv_examples": [
            "agua_inyectada_m3",
            "flowback_disponible_m3",
            "demanda_proxima_m3",
            "frac_en_dias",
            "lat/lon SIMULATED",
        ],
        "not_in_dataset": [
            "lab de calidad de agua en tiempo real",
            "contratos de cisternas",
        ],
        "metrics_used_in_engine": {
            "engine_field": "propose_assignments (L13)",
            "how": "distancia haversine + cupo blend + fractura en ≤14 d → reúso o sumidero",
            "stages_per_well_p50": None,
            "sand_per_stage_t_p50": None,
        },
    }


def list_datasets() -> list[dict[str, Any]]:
    """L13 primero; sims de ruta/clima quedan como apoyo, no como pitch."""
    items: list[dict[str, Any]] = [l13_water_dataset(), adjunto_iv_real()]
    for fname, kind in (
        ("maps_sim.json", "maps"),
        ("weather_sim.json", "weather"),
        ("waze_sim.json", "waze"),
    ):
        raw = _load_json(fname)
        items.append(
            {
                "id": raw.get("dataset_id", fname),
                "kind": kind,
                "label": raw.get("provider_label", fname),
                "source": raw.get("source", "SIMULATED"),
                "connected": True,
                "live": False,
                "note": "Simulado apoyo demo (flete/clima) — no es el core L13.",
            }
        )
    items.append(
        {
            "id": "collective_memory",
            "kind": "memory",
            "label": "Registro trazabilidad + memoria (JSONL/SQLite)",
            "source": "LAB",
            "connected": True,
            "live": True,
            "note": "data/local/l13_traceability.jsonl · curva de aprendizaje desde día 1.",
        }
    )
    return items


def early_warning(weather: dict[str, Any] | None = None) -> dict[str, Any]:
    weather = weather or _load_json("weather_sim.json")
    forecast = weather.get("forecast") or []
    tomorrow = next((d for d in forecast if d.get("label") == "mañana"), None)
    analogs = weather.get("historical_analogs") or []
    wind = float((tomorrow or {}).get("wind_kmh_max") or 0)
    triggered = wind >= 65
    match = next((a for a in analogs if float(a.get("wind_kmh_max") or 0) >= 65), None)
    return {
        "active": triggered,
        "lead": "D-1",
        "lead_hours": 24,
        "title": "Aviso D-1 · flete de agua / cisternas (apoyo, no core L13)",
        "message": (
            f"Mañana viento máx. ~{int(wind)} km/h. "
            "Patrón similar: retrasos de cisternas / ventanas de flete de flowback. "
            "Planificar destinos de lotes hoy (reúso cercano vs sumidero) para no perder el cupo de mezcla."
            if triggered
            else "Sin alerta D-1 por viento/clima en el forecast simulado."
        ),
        "signal": {
            "wind_kmh_max_tomorrow": wind,
            "condition": (tomorrow or {}).get("condition"),
            "date": (tomorrow or {}).get("date"),
        },
        "similar_history": match,
        "operator_action": (
            "No adelantar compra extra 'por si acaso'. "
            "Revisar ETA Waze/Maps y ventana de descarga; mantener buffer mínimo seguro."
            if triggered
            else "Monitoreo rutinario."
        ),
        "fracture_stop_risk": "none",
        "classification": "SIMULATED",
    }


def similar_history() -> list[dict[str, Any]]:
    weather = _load_json("weather_sim.json")
    analogs = weather.get("historical_analogs") or []
    out = []
    for a in analogs:
        out.append(
            {
                "id": a["id"],
                "when": a.get("date"),
                "similarity": "viento_fuerte_descarga_lenta",
                "summary": a.get("what_happened"),
                "sand_overbuy_t": a.get("sand_overbuy_t", 0),
                "fracture_stopped": bool(a.get("fracture_stopped")),
                "shareable": True,
                "private_fields_stripped": True,
            }
        )
    # Synthetic internal-only case (not shared in collaborative mode)
    out.append(
        {
            "id": "int-pad-lc290-2025-08",
            "when": "2025-08-12",
            "similarity": "lead_time_largo_compra_anticipada",
            "summary": "Compra anticipada por lead time cantera; sobraron ~120 t en depósito 9 días.",
            "sand_overbuy_t": 120,
            "fracture_stopped": False,
            "shareable": False,
            "private_fields_stripped": False,
            "note": "Solo uso interno (datos de pad/contrato).",
        }
    )
    return out


def ai_proposal(*, collaborative: bool) -> dict[str, Any]:
    hist = similar_history()
    shareable = [h for h in hist if h.get("shareable")]
    best = min(shareable, key=lambda h: float(h.get("sand_overbuy_t") or 0))
    warning = early_warning()
    sand_saved = 95  # vs peor análogo wx-hist-17
    return {
        "id": "PROP-D1-NO-OVERBUY",
        "title": "Aviso D-1 + no sobrecomprar; reordenar ETA",
        "summary": (
            "Usar el patrón histórico de viento fuerte: avisar el día anterior al operador, "
            "no adelantar toneladas extra, y ajustar llegadas con Waze/Maps simulados. "
            "El set sigue cubierto por stock intermedio existente."
        ),
        "actions": [
            "Emitir alerta D-1 al company man / logística de arena",
            "Congelar compra extra del día (0 t adicionales)",
            "Reordenar ETA de sand boxes según congestión simulada",
            "Registrar resultado: t evitadas vs análogo de sobrecompra",
        ],
        "expected": {
            "sand_t_avoided_overbuy": sand_saved,
            "fracture_stop_risk": 0,
            "early_warning_lead_h": 24,
            "vs_analog": best.get("id"),
        },
        "constraint_ok": True,
        "based_on_history": [best.get("id")] + ([] if collaborative else ["int-pad-lc290-2025-08"]),
        "datasets_used": ["weather_sim_v1", "waze_sim_v1", "google_maps_sim_v1"],
        "collaborative_mode": collaborative,
        "sharing": {
            "enabled": collaborative,
            "shared": "best_historical_similar_only",
            "not_shared": ["pad_ids", "contratos", "costos_internos", "raw_gps"],
        },
        "plus_engine": {
            "available": True,
            "label": "OR-Tools + SimPy (PLUS opcional)",
            "note": "No es el núcleo de LogiRise; sirve si querés replanificar ventanas con el lab L17.",
        },
    }


def build_flow(*, collaborative: bool = False, record: bool = False, chosen_action: str | None = None) -> dict[str, Any]:
    weather = _load_json("weather_sim.json")
    waze = _load_json("waze_sim.json")
    maps = _load_json("maps_sim.json")
    warning = early_warning(weather)
    hist = similar_history()
    if collaborative:
        hist_view = [h for h in hist if h.get("shareable")]
    else:
        hist_view = hist
    proposal = ai_proposal(collaborative=collaborative)

    steps = [
        {
            "step": 1,
            "key": "validated_problem",
            "title": "Problema validado",
            "status": "done",
            "payload": EXAMPLE_PROBLEM,
        },
        {
            "step": 2,
            "key": "connect_datasets",
            "title": "Conecto datasets y sistemas en uso",
            "status": "done",
            "payload": {
                "datasets": list_datasets(),
                "snapshots": {
                    "weather": {"forecast_days": len(weather.get("forecast") or []), "source": weather.get("source")},
                    "waze": {"events": len(waze.get("events") or []), "source": waze.get("source")},
                    "maps": {"routes": len(maps.get("routes") or []), "source": maps.get("source")},
                },
            },
        },
        {
            "step": 3,
            "key": "similar_history",
            "title": "Mejores resultados históricos en similar",
            "status": "done",
            "payload": {
                "mode": "collaborative_best_only" if collaborative else "internal_full",
                "items": hist_view,
                "early_warning": warning,
            },
        },
        {
            "step": 4,
            "key": "ai_proposal",
            "title": "Propuesta de la IA",
            "status": "done",
            "payload": proposal,
        },
    ]

    outcome = None
    if record:
        outcome = {
            "recorded_at": datetime.now(timezone.utc).isoformat(),
            "chosen_action": chosen_action or proposal["id"],
            "result": {
                "sand_t_avoided_overbuy": proposal["expected"]["sand_t_avoided_overbuy"],
                "fracture_stopped": False,
                "note": "Resultado de demo lab (SIMULATED). Listo para memoria colectiva.",
            },
            "knowledge_loop": "problem → datasets → history → proposal → recorded_result",
        }

    return {
        "product": PRODUCT,
        "collaborative": collaborative,
        "collaborative_plus": {
            "enabled": collaborative,
            "description": (
                "PLUS opcional: si colaborás entre empresas, solo se comparte el mejor "
                "resultado histórico similar (sin datos privados)."
            ),
            "if_disabled": "Uso solo entre tu personal / org interna (histórico completo).",
        },
        "early_warning": warning,
        "kpi": {
            "sand_t_avoided_overbuy": proposal["expected"]["sand_t_avoided_overbuy"],
            "fracture_stop_risk": 0,
            "headline": f"~{proposal['expected']['sand_t_avoided_overbuy']} t menos de sobrecompra vs análogo malo",
        },
        "steps": steps,
        "outcome": outcome,
        "honesty": {
            "waze": "SIMULATED",
            "maps": "SIMULATED",
            "weather": "SIMULATED",
            "sand_metric": "DERIVED_DEMO",
            "fracture_constraint": "ASSUMPTION_BUFFER_SUFFICIENT",
        },
    }
