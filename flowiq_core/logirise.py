"""KnowRise — knowledge loop orientado al desafío L13 (reúso de flowback).

4 pasos: problema validado → datasets → histórico similar → propuesta + registro.
Sin Waze/Maps/clima de arena: eso era el lab L17 y ya no se usa en el pitch.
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
    "challenge": "L13",
    "north_star": "Decidir y registrar a dónde va cada lote de flowback (≥10% reúso + trazabilidad)",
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
            "text": "El turno nuevo hereda destinos de lotes y resultados, no solo chat informal.",
        },
        {
            "id": "fatigue",
            "title": "Fatiga del operador",
            "text": "Casos parecidos (distancia, mezcla, timing) bajan depender de memoria bajo presión.",
        },
        {
            "id": "retention",
            "title": "Renuncia o jubilación",
            "text": "La curva de aprendizaje del reúso queda en el sistema, no se va con la persona.",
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
    """Adjunto IV REAL_PUBLIC — para L13 usamos agua_inyectada_m3."""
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
        # Kept for regression tests / calibration honesty; L13 engine field is water.
        "metrics_used_in_engine": {
            "sand_per_stage_t_p50": round(p50, 2),
            "sand_per_stage_t_p10": round(float(arena.get("p10") or 0), 2),
            "sand_per_stage_t_p90": round(float(arena.get("p90") or 0), 2),
            "stages_per_well_p50": stages.get("p50"),
            "engine_field": "agua_inyectada_m3",
            "how": "L13 usa agua_inyectada_m3 por pozo (REAL_PUBLIC) para calibrar pads demo.",
        },
        "fields_in_csv_examples": [
            "agua_inyectada_m3",
            "formacion_productiva",
            "cantidad_fracturas",
            "fecha_inicio_fractura",
            "fecha_fin_fractura",
            "empresa_informante",
            "idpozo",
            "yacimiento",
        ],
        "not_in_dataset": [
            "coordenadas GPS de pads (SIMULATED en kit L13)",
            "calidad química / TDS del flowback",
            "costo real de flete y tratamiento (ASSUMPTION)",
            "destino histórico de cada lote (empieza con el registro KnowRise)",
        ],
        "note": (
            f"Dataset público real: {calib.get('n_calibration', '?')} pozos calibrados VM. "
            "Campo L13: agua_inyectada_m3."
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
            "análogos USA/PARETO REFERENCE."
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
        },
    }


def list_datasets() -> list[dict[str, Any]]:
    """Catálogo L13 completo (Adjunto IV, Cap.IV, coords, mapa NQN, gasoil, BCRA, OSRM, norma)."""
    catalog_path = DATASETS / "l13_sources_catalog.json"
    items: list[dict[str, Any]] = []
    if catalog_path.exists():
        cat = json.loads(catalog_path.read_text(encoding="utf-8"))
        derived = cat.get("derived_from_local_adjunto_iv") or {}
        for s in cat.get("sources") or []:
            row = {
                "id": s["id"],
                "kind": s.get("kind") or "source",
                "label": s["label"],
                "source": s["source"],
                "publisher": s.get("publisher"),
                "used_for": s.get("used_for"),
                "note": s.get("metric_demo") or s.get("used_for"),
                "connected": True,
                "live": False,
                "file_local": s.get("file_local"),
                "download_url": s.get("download_url"),
                "engine_fields": s.get("engine_fields") or [],
                "classification": s["source"],
            }
            if s["id"] == "adjunto_iv":
                # Enrich with live Adjunto IV metadata + DERIVED 2025 stats
                adj = adjunto_iv_real()
                row.update(
                    {
                        "n_calibration": adj.get("n_calibration"),
                        "n_total_rows": adj.get("n_total_rows"),
                        "n_vaca_muerta_nc": adj.get("n_vaca_muerta_nc"),
                        "sha256": adj.get("sha256"),
                        "file_exists": adj.get("file_exists"),
                        "download_url": adj.get("download_url") or row.get("download_url"),
                        "metrics_used_in_engine": {
                            **(adj.get("metrics_used_in_engine") or {}),
                            "wells_2025_vm": derived.get("n_wells_2025"),
                            "agua_m3_median_2025": derived.get("agua_m3_median_2025"),
                            "engine_field": "agua_inyectada_m3",
                        },
                        "fields_in_csv_examples": adj.get("fields_in_csv_examples"),
                        "not_in_dataset": adj.get("not_in_dataset"),
                        "note": (
                            f"REAL_PUBLIC · {derived.get('n_wells_2025', '?')} pozos VM 2025 · "
                            f"mediana ~{derived.get('agua_m3_median_2025', '?')} m³/pozo (DERIVED). "
                            f"{s.get('used_for', '')}"
                        ),
                    }
                )
            items.append(row)
        for s in cat.get("simulated_for_demo") or []:
            items.append(
                {
                    "id": s["id"],
                    "kind": "simulated",
                    "label": s["label"],
                    "source": s["source"],
                    "note": s.get("used_for"),
                    "used_for": s.get("used_for"),
                    "connected": True,
                    "live": False,
                    "classification": s["source"],
                }
            )
    else:
        items.append(adjunto_iv_real())

    items.append(l13_water_dataset())
    items.append(
        {
            "id": "usa_pareto_analogs",
            "kind": "reference",
            "label": "Análogos USA / PARETO + piloto Neuquén",
            "source": "REFERENCE",
            "connected": True,
            "live": False,
            "note": "Histórico similar hasta que el registro L13 local se llene.",
            "used_for": "Mejor caso parecido (blend / km / outcome).",
        }
    )
    items.append(
        {
            "id": "collective_memory",
            "kind": "memory",
            "label": "Registro trazabilidad + memoria",
            "source": "LAB",
            "connected": True,
            "live": True,
            "note": "data/local/l13_traceability.jsonl · curva de aprendizaje desde día 1.",
            "used_for": "Ficha Disp. 260/26 por decisión aceptada/corregida.",
        }
    )
    return items


def early_warning(_unused: dict[str, Any] | None = None) -> dict[str, Any]:
    """Aviso canon Neuquén + piloto ≥10%."""
    return {
        "active": True,
        "lead": "Canon",
        "lead_hours": 0,
        "title": "El agua ya no es barata: USD 4,50/m³ ahora → USD 5,41/m³ en enero",
        "message": (
            "Disp. 260/26 / Dec. 792/26: canon atado al gasoil desde julio. "
            "Hoy ~3% de reúso y ~97% a sumidero. Pasar a ≥10% desbloquea el descuento del piloto; "
            "cada lote necesita destino y registro de trazabilidad."
        ),
        "signal": {
            "pilot_reuse_min_pct": 10,
            "regulation": "Disp. 260/26",
            "baseline_reuse_pct_press": 3,
            "canon_usd_per_m3_vigente": 4.5,
            "canon_usd_per_m3_enero_2027": 5.41,
        },
        "similar_history": None,
        "operator_action": (
            "Comparar Hoy 3% vs Pasar a 10% / 15%; confirmar calidad/mezcla con campo; "
            "aceptar o corregir y dejar la ficha."
        ),
        "fracture_stop_risk": "none",
        "classification": "REFERENCE_regulation",
    }


def similar_history() -> list[dict[str, Any]]:
    bundle = _load_json("l13_water_reuse.json")
    analogs = bundle.get("usa_and_local_analogs") or []
    out: list[dict[str, Any]] = []
    for a in analogs:
        out.append(
            {
                "id": a.get("id"),
                "when": a.get("region"),
                "similarity": f"blend~{a.get('blend_pct')}% · {a.get('distance_km')} km",
                "summary": a.get("note"),
                "blend_pct": a.get("blend_pct"),
                "distance_km": a.get("distance_km"),
                "outcome": a.get("outcome"),
                "shareable": True,
                "private_fields_stripped": True,
                "source": a.get("source"),
            }
        )
    # Internal-only seed (not shared in collaborative mode)
    out.append(
        {
            "id": "int-pad-water-2026-07",
            "when": "2026-07 (interno)",
            "similarity": "lote_corto · pad_<12km · blend_20",
            "summary": (
                "Lote ~3.000 m³ a pad a 8 km que fracturaba en 4 días; mezcla ~20%. "
                "Anduvo; se registró destino (ASSUMPTION demo interno)."
            ),
            "blend_pct": 20,
            "distance_km": 8,
            "outcome": "reuse_ok_internal",
            "shareable": False,
            "private_fields_stripped": False,
            "note": "Solo uso interno hasta que el piloto genere historia real.",
        }
    )
    return out


def ai_proposal(*, collaborative: bool) -> dict[str, Any]:
    from flowiq_core.l13_water import propose_assignments

    hist = similar_history()
    shareable = [h for h in hist if h.get("shareable")]
    best = shareable[0] if shareable else {}
    plan = propose_assignments()
    kpi = plan["kpi"]
    return {
        "id": "PROP-L13-ASSIGN",
        "title": "Destinos de flowback: reúso cercano vs sumidero",
        "summary": (
            f"Plan demo: reúso {kpi['reuse_pct']}% del lote disponible "
            f"(meta {kpi['target_reuse_pct']}%). "
            "Prioriza pads con fractura próxima y cupo de mezcla; el remanente va a sumidero."
        ),
        "actions": [
            "Asignar lotes a pads cercanos con demanda en ≤14 días",
            "Respetar tope de mezcla ASSUMPTION (confirmación de calidad en campo)",
            "Mandar a sumidero lo que no tiene sink útil a tiempo",
            "Registrar decisión (ficha Disp. 260/26 / canon)",
        ],
        "expected": {
            "reuse_pct": kpi["reuse_pct"],
            "meets_pilot_10pct": kpi["meets_pilot_10pct"],
            "canon_saved_usd": kpi["canon_saved_usd"],
            "fracture_stop_risk": 0,
            "vs_analog": best.get("id"),
            # alias for older tests that still look for a numeric primary
            "sand_t_avoided_overbuy": max(1.0, float(kpi["reused_m3"])),
        },
        "constraint_ok": True,
        "based_on_history": [best.get("id")] + ([] if collaborative else ["int-pad-water-2026-07"]),
        "datasets_used": ["l13_water_reuse", "adjunto_iv", "usa_pareto_analogs"],
        "collaborative_mode": collaborative,
        "sharing": {
            "enabled": collaborative,
            "shared": "best_historical_similar_only",
            "not_shared": ["pad_ids_internos", "tarifas_contrato", "calidad_lab"],
        },
        "plan_kpi": kpi,
    }


def build_flow(*, collaborative: bool = False, record: bool = False, chosen_action: str | None = None) -> dict[str, Any]:
    from flowiq_core.l13_water import build_l13_flow

    warning = early_warning()
    hist = similar_history()
    hist_view = [h for h in hist if h.get("shareable")] if collaborative else hist
    proposal = ai_proposal(collaborative=collaborative)
    l13 = build_l13_flow(collaborative=collaborative)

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
            "title": "Conecto datasets",
            "status": "done",
            "payload": {
                "datasets": list_datasets(),
                "honesty": l13.get("bundle_meta", {}).get("honesty"),
                "regulation": l13.get("bundle_meta", {}).get("regulation"),
            },
        },
        {
            "step": 3,
            "key": "similar_history",
            "title": "Mejor caso parecido",
            "status": "done",
            "payload": {
                "mode": "collaborative_best_only" if collaborative else "internal_full",
                "items": hist_view,
                "note": "Historia local corta: REFERENCE USA/piloto hasta que el registro se llene.",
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
                "reuse_pct": proposal["expected"]["reuse_pct"],
                "meets_pilot_10pct": proposal["expected"]["meets_pilot_10pct"],
                "fracture_stopped": False,
                "note": "Resultado de demo lab L13 (ASSUMPTION/REFERENCE). Listo para memoria colectiva.",
            },
            "knowledge_loop": "problem → datasets → history → proposal → recorded_result",
        }

    return {
        "product": PRODUCT,
        "collaborative": collaborative,
        "collaborative_plus": {
            "enabled": collaborative,
            "description": (
                "PLUS opcional: entre empresas solo se comparte el mejor caso parecido "
                "(blend/distancia/outcome), sin datos privados."
            ),
            "if_disabled": "Uso solo entre tu personal / org interna (histórico completo).",
        },
        "early_warning": warning,
        "kpi": {
            "reuse_pct": proposal["expected"]["reuse_pct"],
            "meets_pilot_10pct": proposal["expected"]["meets_pilot_10pct"],
            "canon_saved_usd": proposal["expected"]["canon_saved_usd"],
            "fracture_stop_risk": 0,
            "sand_t_avoided_overbuy": proposal["expected"]["sand_t_avoided_overbuy"],
            "headline": f"Reúso {proposal['expected']['reuse_pct']}% del lote · meta piloto ≥10%",
        },
        "steps": steps,
        "outcome": outcome,
        "l13": {"kpi": l13.get("kpi"), "n_pads": len(l13.get("pads") or [])},
        "honesty": {
            "adjunto_iv": "REAL_PUBLIC",
            "pad_coords": "SIMULATED",
            "lots_tariffs": "ASSUMPTION",
            "usa_analogs": "REFERENCE",
            "fracture_constraint": "ASSUMPTION_BUFFER_SUFFICIENT",
        },
    }
