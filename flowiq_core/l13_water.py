"""KnowRise L13 — reúso de agua recuperada (flowback) + trazabilidad.

Problema: a dónde va cada lote (reúso en otro pad vs sumidero), con meta ≥10%
piloto (Neuquén) y registro de decisión (trazabilidad tipo Disp. 260/26 / canon).

Datos:
- Adjunto IV agua_inyectada_m3 → REAL_PUBLIC (calibración por pozo/pad demo)
- Coordenadas pad/sumidero → SIMULATED (distancias demo)
- Lotes flowback / blend max / tarifas → ASSUMPTION o REFERENCE prensa
- Análogos USA/PARETO → REFERENCE
"""

from __future__ import annotations

import json
import math
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_PATH = ROOT / "demo" / "datasets" / "l13_water_reuse.json"
REGISTRY_PATH = ROOT / "data" / "local" / "l13_traceability.jsonl"

PRODUCT = {
    "name": "KnowRise",
    "challenge": "L13",
    "tagline": "From individual experience to collective intelligence",
    "focus": "Reutilización de agua recuperada (flowback)",
}


def load_bundle() -> dict[str, Any]:
    return json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))


def _hav_km(a: dict[str, Any], b: dict[str, Any]) -> float:
    r = 6371.0
    lat1, lon1 = math.radians(float(a["lat"])), math.radians(float(a["lon"]))
    lat2, lon2 = math.radians(float(b["lat"])), math.radians(float(b["lon"]))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def _cost_reuse(vol: float, dist_km: float, t: dict[str, float]) -> dict[str, float]:
    treat = vol * float(t["treat_usd_per_m3"])
    haul = vol * dist_km * float(t["haul_usd_per_m3_km"])
    # reusing avoids paying fresh canon on that volume (REFERENCE/ASSUMPTION framing)
    canon_saved = vol * float(t["canon_usd_per_m3_fresh"])
    total = treat + haul
    return {
        "treat_usd": round(treat, 2),
        "haul_usd": round(haul, 2),
        "canon_saved_usd": round(canon_saved, 2),
        "net_usd": round(total - canon_saved, 2),
        "total_spend_usd": round(total, 2),
    }


def _cost_dispose(vol: float, dist_km: float, t: dict[str, float]) -> dict[str, float]:
    haul = vol * dist_km * float(t["haul_usd_per_m3_km"])
    disp = vol * float(t["disposal_usd_per_m3"])
    total = haul + disp
    return {
        "haul_usd": round(haul, 2),
        "disposal_usd": round(disp, 2),
        "canon_saved_usd": 0.0,
        "net_usd": round(total, 2),
        "total_spend_usd": round(total, 2),
    }


def propose_assignments(bundle: dict[str, Any] | None = None) -> dict[str, Any]:
    b = bundle or load_bundle()
    pads = b["pads"]
    disposals = b["disposals"]
    tariffs = b["tariffs_assumption"]
    target_pct = float(b["policy_target_reuse_pct"])
    max_blend = float(b["max_blend_pct_assumption"])

    # Sources: pads with available lot, sorted by urgency (soonest frac demanders are sinks)
    sources = sorted(pads, key=lambda p: -float(p["flowback_disponible_m3"]))
    sinks = sorted(pads, key=lambda p: float(p["frac_en_dias"]))

    assignments: list[dict[str, Any]] = []
    reused_total = 0.0
    disposed_total = 0.0
    used_sink_vol: dict[str, float] = {p["id"]: 0.0 for p in pads}

    for src in sources:
        remaining = float(src["flowback_disponible_m3"])
        if remaining <= 0:
            continue
        # try reuse to nearest sink with upcoming frac and blend room
        best: dict[str, Any] | None = None
        for sk in sinks:
            if sk["id"] == src["id"]:
                continue
            demand = float(sk["demanda_proxima_m3"])
            already = used_sink_vol[sk["id"]]
            room = max(0.0, demand * (max_blend / 100.0) - already)
            if room < 200:
                continue
            days = float(sk["frac_en_dias"])
            if days > 14:
                continue
            dist = _hav_km(src, sk)
            if dist > 45:  # too far for demo preference
                continue
            take = min(remaining, room)
            costs = _cost_reuse(take, dist, tariffs)
            score = costs["net_usd"] + dist * 50  # prefer nearer + better net
            # prefer sinks fracturing sooner
            score += days * 100
            cand = {
                "from_pad": src["id"],
                "to": sk["id"],
                "to_type": "reuse_pad",
                "volume_m3": round(take, 1),
                "distance_km": round(dist, 1),
                "frac_en_dias": days,
                "blend_pct_on_demand": round(100.0 * take / demand, 1) if demand else None,
                "costs": costs,
                "why": (
                    f"Lote {take:.0f} m³ de {src['id']} → {sk['id']} "
                    f"({dist:.1f} km), fractura en {days:.0f} d; "
                    f"mezcla ~{100.0 * take / demand:.0f}% de la demanda próxima "
                    f"(tope ASSUMPTION {max_blend:.0f}%)."
                ),
                "_score": score,
            }
            if best is None or score < best["_score"]:
                best = cand
        if best is not None:
            best.pop("_score", None)
            assignments.append(best)
            reused_total += best["volume_m3"]
            used_sink_vol[best["to"]] += best["volume_m3"]
            remaining -= best["volume_m3"]

        if remaining >= 200:
            # dispose to nearest sumidero
            d0 = min(disposals, key=lambda d: _hav_km(src, d))
            dist = _hav_km(src, d0)
            costs = _cost_dispose(remaining, dist, tariffs)
            assignments.append(
                {
                    "from_pad": src["id"],
                    "to": d0["id"],
                    "to_type": "disposal",
                    "to_label": d0.get("label"),
                    "volume_m3": round(remaining, 1),
                    "distance_km": round(dist, 1),
                    "costs": costs,
                    "why": (
                        f"Remanente {remaining:.0f} m³ de {src['id']} → {d0.get('label', d0['id'])} "
                        f"({dist:.1f} km): sin sink cercano/con cupo de mezcla a tiempo."
                    ),
                }
            )
            disposed_total += remaining

    available = sum(float(p["flowback_disponible_m3"]) for p in pads)
    reuse_pct = 100.0 * reused_total / available if available else 0.0
    meets_pilot = reuse_pct >= target_pct - 1e-6

    baseline_all_dispose = []
    base_spend = 0.0
    for src in sources:
        vol = float(src["flowback_disponible_m3"])
        d0 = min(disposals, key=lambda d: _hav_km(src, d))
        dist = _hav_km(src, d0)
        c = _cost_dispose(vol, dist, tariffs)
        base_spend += c["total_spend_usd"]
        baseline_all_dispose.append({"from_pad": src["id"], "to": d0["id"], "volume_m3": vol, "costs": c})

    plan_spend = sum(float(a["costs"]["total_spend_usd"]) for a in assignments)
    plan_canon_saved = sum(float(a["costs"].get("canon_saved_usd") or 0) for a in assignments)

    return {
        "assignments": assignments,
        "kpi": {
            "available_m3": round(available, 1),
            "reused_m3": round(reused_total, 1),
            "disposed_m3": round(disposed_total, 1),
            "reuse_pct": round(reuse_pct, 1),
            "target_reuse_pct": target_pct,
            "meets_pilot_10pct": meets_pilot,
            "plan_spend_usd": round(plan_spend, 2),
            "baseline_all_dispose_usd": round(base_spend, 2),
            "canon_saved_usd": round(plan_canon_saved, 2),
            "improvement_vs_all_dispose_usd": round(base_spend - plan_spend + plan_canon_saved, 2),
        },
        "baseline_all_dispose": baseline_all_dispose,
    }


def build_l13_flow(*, collaborative: bool = False) -> dict[str, Any]:
    b = load_bundle()
    plan = propose_assignments(b)
    analogs = b.get("usa_and_local_analogs") or []
    if collaborative:
        analogs = [a for a in analogs if "REFERENCE" in str(a.get("source", ""))]

    problem = {
        "id": "L13-FLOWBACK-REUSE",
        "challenge": "L13",
        "title": "Reutilización de agua recuperada (flowback)",
        "status": "validated",
        "statement": (
            "El agua de fractura dejó de ser 'barata de tirar': canon provincial (Disp. 260/26) "
            "y meta de piloto ≥10% reúso para descuento. Hoy ~3% se reusa; el 97% va a sumidero. "
            "Hay que decidir a dónde va cada lote: tratar/reusar en un pad cercano que fracture pronto, "
            "o disponer. Distancias importan."
        ),
        "non_goals": [
            "No reemplazar al ingeniero de agua: propone y registra; el humano acepta/corrige.",
            "No inventar calidad química: blend máximo es ASSUMPTION y debe confirmar campo.",
        ],
        "success_metric": {
            "primary": "reuse_pct_vs_available_lot",
            "constraint": "no_risk_frac_stop_ASSUMPTION_buffer",
            "regulatory": "traceability_record_per_lot",
        },
    }

    steps = [
        {
            "step": 1,
            "key": "validated_problem",
            "title": "Problema validado",
            "payload": problem,
        },
        {
            "step": 2,
            "key": "connect_datasets",
            "title": "Conecto datasets",
            "payload": {
                "sources": b.get("sources"),
                "honesty": b.get("honesty"),
                "regulation": b.get("regulation"),
                "n_pads": len(b["pads"]),
                "n_disposals": len(b["disposals"]),
            },
        },
        {
            "step": 3,
            "key": "similar_history",
            "title": "Mejor caso parecido",
            "payload": {
                "note": (
                    "Historia local aún corta: arrancamos con REFERENCE (USA/PARETO + piloto prensa). "
                    "La historia operativa empieza con ustedes."
                ),
                "items": analogs,
            },
        },
        {
            "step": 4,
            "key": "ai_proposal",
            "title": "Propuesta de la IA",
            "payload": plan,
        },
    ]

    return {
        "product": PRODUCT,
        "collaborative": collaborative,
        "bundle_meta": {
            "dataset_id": b["dataset_id"],
            "honesty": b["honesty"],
            "regulation": b["regulation"],
            "tariffs_assumption": b["tariffs_assumption"],
        },
        "pads": b["pads"],
        "disposals": b["disposals"],
        "steps": steps,
        "plan": plan,
        "kpi": plan["kpi"],
        "decision_rule": "KnowRise propone destino por lote; el operador acepta o corrige. Queda registro de trazabilidad.",
    }


def list_cases() -> list[dict[str, Any]]:
    """Escenarios didácticos sobre el mismo bundle (cambian énfasis / filtro)."""
    return [
        {
            "id": "c1_balance_10",
            "title": "Meta piloto ≥10%",
            "blurb": "Asignación base: maximizar reúso cercano sin pasar blend ASSUMPTION.",
        },
        {
            "id": "c2_prefer_near",
            "title": "Priorizar pads <15 km",
            "blurb": "Si el flete domina, preferir sinks cercanos aunque el sumidero esté 'fácil'.",
        },
        {
            "id": "c3_urgent_frac",
            "title": "Fractura en ≤4 días",
            "blurb": "Primero llenar demanda de pads que fracturean ya.",
        },
        {
            "id": "c4_far_dispose",
            "title": "Lejos → sumidero",
            "blurb": "Lotes sin sink útil a tiempo van a disposición (honesto).",
        },
        {
            "id": "c5_register_only",
            "title": "Solo trazabilidad",
            "blurb": "Aceptar plan y emitir ficha Disp. 260/26 / canon — el registro ES el valor.",
        },
    ]


def build_demo(case_id: str | None = None) -> dict[str, Any]:
    flow = build_l13_flow(collaborative=False)
    case = next((c for c in list_cases() if c["id"] == case_id), list_cases()[0])
    plan = flow["plan"]
    # light case filters for narrative (same optimizer; filter view)
    assigns = list(plan["assignments"])
    if case["id"] == "c2_prefer_near":
        assigns = [a for a in assigns if a.get("to_type") != "reuse_pad" or float(a["distance_km"]) <= 15]
    elif case["id"] == "c3_urgent_frac":
        assigns = [
            a
            for a in assigns
            if a.get("to_type") != "reuse_pad" or float(a.get("frac_en_dias") or 99) <= 4
        ] or assigns
    elif case["id"] == "c4_far_dispose":
        assigns = [a for a in assigns if a.get("to_type") == "disposal"] or assigns

    return {
        **flow,
        "case": case,
        "cases_available": list_cases(),
        "plan_view": {**plan, "assignments": assigns},
        "persona": {
            "name": "Mariano",
            "role": "Ingeniero de agua / coordinación de fluidos",
            "context": "Decide destino de cada lote de flowback · planilla hoy → KnowRise mañana",
        },
    }


def register_decision(
    *,
    case_id: str,
    accepted: bool,
    assignments: list[dict[str, Any]],
    operator_note: str = "",
    corrections: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Paso 5: registro trazabilidad (equivalente operacional a lo que pide la provincia)."""
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    rid = str(uuid.uuid4())
    record = {
        "id": rid,
        "ts": datetime.now(timezone.utc).isoformat(),
        "challenge": "L13",
        "case_id": case_id,
        "accepted": accepted,
        "operator_note": operator_note,
        "assignments": assignments,
        "corrections": corrections or [],
        "regulatory_frame": "Disp. 260/26 + piloto reúso ≥10% (trazabilidad de destino)",
        "classification": "VALIDATED_EXPERIMENTAL_lab",
    }
    with REGISTRY_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    # also memory store briefly
    try:
        from flowiq_core.experience import Experience
        from flowiq_core.memory_store import CollectiveMemoryStore

        exp = Experience(
            id=rid,
            org="org_experimental_A",
            problem_type="l13_water_reuse",
            context={"case_id": case_id, "challenge": "L13", "material": "water"},
            missing_info=[],
            decision=operator_note or ("accepted" if accepted else "corrected"),
            policy="l13_assignment",
            expected={},
            observed={"n_assignments": float(len(assignments)), "accepted": 1.0 if accepted else 0.0},
            constraints={"pilot_reuse_min_pct": 10.0},
            evidence_level="simulated",
            model_version="knowrise-l13",
        )
        CollectiveMemoryStore().save_experience(
            exp,
            author_experimental="Mariano",
            limitations="Demo lab; calidad de agua no medida.",
            applicability={"material": "water", "challenge": "L13"},
        )
    except Exception:
        pass
    return {
        "id": rid,
        "persisted": True,
        "path": str(REGISTRY_PATH),
        "ficha": {
            "titulo": "Ficha de trazabilidad de destino de agua (demo)",
            "record_id": rid,
            "n_lotes": len(assignments),
            "nota": operator_note,
            "marco": record["regulatory_frame"],
        },
    }
