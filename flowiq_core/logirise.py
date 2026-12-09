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
    "id": "P-OVERBUY-SAND-01",
    "title": "Sobrecompra / sobre-movimiento de arena con stock de sobra",
    "status": "validated",
    "validated_by": "mentor_field_signal",
    "statement": (
        "Hoy el set no se frena: hay stock intermedio de sobra. "
        "El problema logístico es comprar o mover arena de más "
        "(ineficiencia de manejo de stock e información), no la falta de arena."
    ),
    "non_goals": [
        "No optimizar para 'evitar que pare el fracking' — eso ya funciona con buffer.",
        "No reemplazar la sala de fractura ni el set.",
    ],
    "success_metric": {
        "primary": "sand_t_avoided_overbuy",
        "constraint": "fracture_stop_risk == 0",
        "secondary": ["early_warning_lead_h", "calls_avoided"],
    },
    "domain": "sand_logistics_knowledge",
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
            "engine_field": "OperationalBelief.sand_per_stage_t",
            "how": "p50 de tn arena/etapa (filtro Vaca Muerta NC) → SimPy/OR-Tools",
        },
        "fields_in_csv_examples": [
            "formacion_productiva",
            "cantidad_fracturas",
            "arena_bombeada_nacional_tn",
            "arena_bombeada_importada_tn",
            "agua_inyectada_m3",
            "fecha_inicio_fractura",
            "fecha_fin_fractura",
            "empresa_informante",
            "longitud_rama_horizontal_m",
        ],
        "not_in_dataset": [
            "tiempos de descarga",
            "GPS / ETA camiones",
            "pedidos / despachos",
            "costos contractuales USD/h",
        ],
        "note": (
            f"Dataset público real: {calib.get('n_calibration', '?')} pozos calibrados VM. "
            f"En el motor usamos p50 ≈ {p50:.0f} t arena/etapa (DERIVED)."
        ),
    }


def list_datasets() -> list[dict[str, Any]]:
    items = []
    for fname, kind in (
        ("weather_sim.json", "weather"),
        ("waze_sim.json", "waze"),
        ("maps_sim.json", "maps"),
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
                "note": "Simulado para demo — no hay API real conectada.",
            }
        )
    items.append(adjunto_iv_real())
    items.append(
        {
            "id": "collective_memory",
            "kind": "memory",
            "label": "Memoria de experiencias (SQLite local)",
            "source": "LAB",
            "connected": True,
            "live": True,
            "note": "Históricos aplicables del laboratorio.",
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
        "title": "Aviso día anterior — patrón climático similar",
        "message": (
            f"Mañana viento máx. ~{int(wind)} km/h. "
            "Ya pasó algo similar: con ese viento se tendió a sobrecomprar arena "
            "aunque el set no se detuvo."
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
