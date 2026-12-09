"""KnowRise L13 — reúso de agua recuperada (flowback) + trazabilidad.

Problema: a dónde va cada lote (reúso en otro pad vs sumidero), con meta ≥10%
piloto (Neuquén, según prensa) y registro de destino (listo para la verificación
que anuncia el Decreto 792/26 Art. 6).

Regla económica: un lote se reúsa solo si el neto es positivo:
  canon evitado + sumidero evitado (flete + disposición) − tratamiento − flete pad→pad.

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


def _road_km(a: dict[str, Any], b: dict[str, Any], *, factor: float = 1.35) -> float:
    """Distancia por ruta estilo OSRM (ASSUMPTION): haversine × factor vial."""
    return _hav_km(a, b) * factor


def _cost_reuse(
    vol: float, dist_km: float, t: dict[str, float], *, sump_km: float = 0.0
) -> dict[str, float]:
    """Reúso vs mandar el mismo lote al sumidero más cercano (sump_km)."""
    treat = vol * float(t["treat_usd_per_m3"])
    haul = vol * dist_km * float(t["haul_usd_per_m3_km"])
    # reusar evita comprar agua fresca (canon) y evita el viaje + tarifa de sumidero
    canon_saved = vol * float(t["canon_usd_per_m3_fresh"])
    avoided_disposal = _cost_dispose(vol, sump_km, t)["total_spend_usd"]
    total = treat + haul
    return {
        "treat_usd": round(treat, 2),
        "haul_usd": round(haul, 2),
        "canon_saved_usd": round(canon_saved, 2),
        "avoided_disposal_usd": round(avoided_disposal, 2),
        "net_usd": round(total - canon_saved, 2),
        "net_saving_usd": round(canon_saved + avoided_disposal - total, 2),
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


def _fresh_water_cost_context(b: dict[str, Any]) -> dict[str, Any]:
    """Canon Neuquén = gasoil × FX BCRA → USD (REFERENCE prensa)."""
    ctx = b.get("cost_context_neuquen") or {}
    t = b["tariffs_assumption"]
    # mediana oficial pitch ~78k; DERIVED Adjunto IV 2025 local ~77.024
    med = float(ctx.get("agua_m3_por_pozo_mediana_oficial") or 77024)
    c_now = float(t.get("canon_usd_per_m3_fresh") or 4.5)
    c_jan = float(t.get("canon_usd_per_m3_jan2027") or 5.41)
    pads_water = [float(p["agua_inyectada_m3"]) for p in b["pads"]]
    pads_water.sort()
    kit_med = pads_water[len(pads_water) // 2] if pads_water else med
    return {
        **ctx,
        "canon_formula": "litros Oil Grado 3/m³ × precio surtidor / dólar BCRA",
        "canon_litros_gasoil_julio_2026": 2.5,
        "canon_litros_gasoil_enero_2027": 3.0,
        "adjunto_iv_2025_wells_derived": 457,
        "adjunto_iv_2025_median_m3_derived": 77023.7,
        "capitulo_iv_2026_reference": {
            "agua_mm3_ene_oct": 16.75,
            "n_wells": 3029,
        },
        "canon_usd_per_m3_vigente": c_now,
        "canon_usd_per_m3_enero_2027": c_jan,
        "canon_usd_por_pozo_mediana_oficial_vigente": round(med * c_now, 0),
        "canon_usd_por_pozo_mediana_oficial_enero_2027": round(med * c_jan, 0),
        "kit_pads_agua_inyectada_m3_median": round(kit_med, 1),
        "kit_pads_canon_usd_vigente_si_todo_fresco": round(kit_med * c_now, 0),
        "distance_model": "OSRM-style ASSUMPTION · haversine × 1.35",
        "headline": (
            f"Canon = gasoil (2,5 L/m³ hoy → 3 L en ene-2027) × FX BCRA: "
            f"USD {c_now:.2f}/m³ vigente · USD {c_jan:.2f}/m³ enero. "
            f"Adjunto IV 2025: mediana ~77.024 m³/pozo → ~USD {med * c_now / 1000:.0f}–"
            f"{med * c_jan / 1000:.0f} mil/pozo sin descuento."
        ),
    }


def propose_assignments(
    bundle: dict[str, Any] | None = None,
    *,
    target_reuse_pct: float | None = None,
    stop_at_target: bool = True,
) -> dict[str, Any]:
    """Asigna lotes a pads (reúso) o sumidero hasta alcanzar target_reuse_pct.

    stop_at_target=True: deja de reusar al llegar al % pedido (útil para 3/10/15).
    """
    b = bundle or load_bundle()
    pads = b["pads"]
    disposals = b["disposals"]
    tariffs = b["tariffs_assumption"]
    target_pct = float(
        target_reuse_pct
        if target_reuse_pct is not None
        else b.get("policy_target_reuse_pct", 10)
    )
    max_blend = float(b["max_blend_pct_assumption"])
    available = sum(float(p["flowback_disponible_m3"]) for p in pads)
    reuse_budget = available * (target_pct / 100.0)

    sources = sorted(pads, key=lambda p: -float(p["flowback_disponible_m3"]))
    sinks = [p for p in pads if float(p["frac_en_dias"]) <= 14]

    def nearest_sump(src: dict[str, Any]) -> tuple[dict[str, Any], float]:
        d0 = min(disposals, key=lambda d: _road_km(src, d))
        return d0, _road_km(src, d0)

    assignments: list[dict[str, Any]] = []
    reused_total = 0.0
    disposed_total = 0.0
    used_sink_vol: dict[str, float] = {p["id"]: 0.0 for p in pads}
    remaining_by_src: dict[str, float] = {
        p["id"]: float(p["flowback_disponible_m3"]) for p in pads
    }
    # mejor reúso que la IA miró y descartó por plata (neto ≤ 0), por pad origen
    rejected: dict[str, dict[str, Any]] = {}
    had_positive: set[str] = set()

    # Greedy: el lote con mayor ahorro neto por m³ primero, solo si el neto > 0
    while True:
        if stop_at_target and reused_total >= reuse_budget - 1e-6:
            break
        best: dict[str, Any] | None = None
        for src in sources:
            remaining = remaining_by_src[src["id"]]
            if remaining < 200:
                continue
            room_target = reuse_budget - reused_total if stop_at_target else remaining
            if room_target < 200:
                continue
            _, sump_km = nearest_sump(src)
            for sk in sinks:
                if sk["id"] == src["id"]:
                    continue
                demand = float(sk["demanda_proxima_m3"])
                room = max(0.0, demand * (max_blend / 100.0) - used_sink_vol[sk["id"]])
                take = min(remaining, room, room_target)
                if take < 200:
                    continue
                dist = _road_km(src, sk)  # OSRM-style ASSUMPTION
                days = float(sk["frac_en_dias"])
                costs = _cost_reuse(take, dist, tariffs, sump_km=sump_km)
                per_m3 = costs["net_saving_usd"] / take
                if per_m3 <= 0:
                    prev = rejected.get(src["id"])
                    if prev is None or per_m3 > prev["net_saving_per_m3"]:
                        rejected[src["id"]] = {
                            "to": sk["id"],
                            "distance_km": round(dist, 1),
                            "volume_m3": round(take, 1),
                            "net_saving_per_m3": round(per_m3, 2),
                            "net_saving_usd": costs["net_saving_usd"],
                            "costs": costs,
                        }
                    continue
                had_positive.add(src["id"])
                cand = {
                    "from_pad": src["id"],
                    "to": sk["id"],
                    "to_type": "reuse_pad",
                    "volume_m3": round(take, 1),
                    "distance_km": round(dist, 1),
                    "distance_model": "OSRM_style_ASSUMPTION",
                    "frac_en_dias": days,
                    "blend_pct_on_demand": round(100.0 * take / demand, 1) if demand else None,
                    "costs": costs,
                    "why": (
                        f"Lote {take:.0f} m³ de {src['id']} → {sk['id']} "
                        f"({dist:.1f} km ruta), fractura en {days:.0f} d; "
                        f"mezcla ~{100.0 * take / demand:.0f}% (tope ASSUMPTION {max_blend:.0f}%). "
                        f"Ahorro neto USD {costs['net_saving_usd']:,.0f} "
                        "(canon + sumidero evitados − tratamiento − flete)."
                    ),
                    "_score": (-per_m3, days),
                }
                if best is None or cand["_score"] < best["_score"]:
                    best = cand
        if best is None:
            break
        best.pop("_score", None)
        assignments.append(best)
        reused_total += best["volume_m3"]
        used_sink_vol[best["to"]] += best["volume_m3"]
        remaining_by_src[best["from_pad"]] -= best["volume_m3"]

    for src in sources:
        remaining = remaining_by_src[src["id"]]
        if remaining < 50:
            continue
        d0, dist = nearest_sump(src)
        costs = _cost_dispose(remaining, dist, tariffs)
        rej = None if src["id"] in had_positive else rejected.get(src["id"])
        if rej is not None:
            reason = "flete_se_come_el_ahorro"
            why_tail = (
                f"reusar {rej['volume_m3']:.0f} m³ en {rej['to']} ({rej['distance_km']} km) "
                f"da neto USD {rej['net_saving_usd']:,.0f}: el flete se come el ahorro."
            )
        elif stop_at_target and reused_total >= reuse_budget - 200:
            reason = "meta_alcanzada"
            why_tail = f"meta de reúso {target_pct:.0f}% ya cubierta."
        else:
            reason = "sin_cupo_de_mezcla"
            why_tail = "sin pad por fracturar con cupo de mezcla."
        assignments.append(
            {
                "from_pad": src["id"],
                "to": d0["id"],
                "to_type": "disposal",
                "to_label": d0.get("label"),
                "volume_m3": round(remaining, 1),
                "distance_km": round(dist, 1),
                "distance_model": "OSRM_style_ASSUMPTION",
                "costs": costs,
                "reason": reason,
                "rejected_reuse": rej,
                "why": (
                    f"{remaining:.0f} m³ de {src['id']} → {d0.get('label', d0['id'])} "
                    f"({dist:.1f} km ruta): {why_tail}"
                ),
            }
        )
        disposed_total += remaining

    reuse_pct = 100.0 * reused_total / available if available else 0.0
    # tolerancia: el cupo target puede quedar en 9.999…% por redondeo de m³
    meets_pilot = reuse_pct + 0.05 >= 10.0

    baseline_all_dispose = []
    base_spend = 0.0
    for src in sources:
        vol = float(src["flowback_disponible_m3"])
        d0 = min(disposals, key=lambda d: _road_km(src, d))
        dist = _road_km(src, d0)
        c = _cost_dispose(vol, dist, tariffs)
        base_spend += c["total_spend_usd"]
        baseline_all_dispose.append({"from_pad": src["id"], "to": d0["id"], "volume_m3": vol, "costs": c})

    # status-quo 3%: cost of only reusing 3% (for comparison KPI)
    status_quo = None
    if abs(target_pct - 3.0) > 0.05:
        status_quo = propose_assignments(b, target_reuse_pct=3.0, stop_at_target=True)

    plan_spend = sum(float(a["costs"]["total_spend_usd"]) for a in assignments)
    plan_canon_saved = sum(float(a["costs"].get("canon_saved_usd") or 0) for a in assignments)
    fresh_ctx = _fresh_water_cost_context(b)

    kpi = {
        "available_m3": round(available, 1),
        "reused_m3": round(reused_total, 1),
        "disposed_m3": round(disposed_total, 1),
        "reuse_pct": round(reuse_pct, 1),
        "target_reuse_pct": target_pct,
        "baseline_industry_reuse_pct": float(b.get("baseline_reuse_pct") or 3),
        "meets_pilot_10pct": meets_pilot,
        "plan_spend_usd": round(plan_spend, 2),
        "baseline_all_dispose_usd": round(base_spend, 2),
        "canon_saved_usd": round(plan_canon_saved, 2),
        "improvement_vs_all_dispose_usd": round(base_spend - plan_spend + plan_canon_saved, 2),
        # neto real del plan vs mandar todo a sumidero (incluye tratamiento y flete)
        "net_saving_usd": round(base_spend - plan_spend + plan_canon_saved, 2),
        "canon_usd_per_m3_vigente": fresh_ctx["canon_usd_per_m3_vigente"],
        "canon_usd_per_m3_enero_2027": fresh_ctx["canon_usd_per_m3_enero_2027"],
        "treat_usd_per_m3": float(tariffs["treat_usd_per_m3"]),
    }
    if status_quo is not None:
        sq = status_quo["kpi"]
        kpi["vs_hoy_3pct"] = {
            "reuse_pct_hoy": sq["reuse_pct"],
            "canon_saved_hoy_usd": sq["canon_saved_usd"],
            "canon_saved_extra_usd": round(plan_canon_saved - sq["canon_saved_usd"], 2),
            "plan_spend_hoy_usd": sq["plan_spend_usd"],
            "net_saving_hoy_usd": sq["net_saving_usd"],
            "net_saving_extra_usd": round(
                base_spend - plan_spend + plan_canon_saved - sq["net_saving_usd"], 2
            ),
        }

    return {
        "assignments": assignments,
        "kpi": kpi,
        "cost_context": fresh_ctx,
        "baseline_all_dispose": baseline_all_dispose,
    }


def build_l13_flow(*, collaborative: bool = False, target_reuse_pct: float | None = None) -> dict[str, Any]:
    b = load_bundle()
    plan = propose_assignments(b, target_reuse_pct=target_reuse_pct, stop_at_target=True)
    analogs = b.get("usa_and_local_analogs") or []
    if collaborative:
        analogs = [a for a in analogs if "REFERENCE" in str(a.get("source", ""))]
    cost = plan.get("cost_context") or _fresh_water_cost_context(b)

    problem = {
        "id": "L13-FLOWBACK-REUSE",
        "challenge": "L13",
        "title": "Reutilización de agua recuperada (flowback)",
        "status": "validated",
        "statement": (
            "Desde julio 2026 el canon de agua en Neuquén está atado al gasoil (Dec. 792/26): "
            f"~USD {cost['canon_usd_per_m3_vigente']:.2f}/m³ hoy y ~USD {cost['canon_usd_per_m3_enero_2027']:.2f}/m³ "
            "en enero 2027. Hoy ~3% del flowback se reusa y ~97% va a sumidero (estimación sectorial). "
            "Meta ≥10% (piloto con descuento, según prensa): decidir lote a lote si conviene "
            "reusar en un pad cercano o mandar al sumidero."
        ),
        "non_goals": [
            "No reemplazar al ingeniero de agua: propone y registra; el humano acepta/corrige.",
            "No inventar calidad química: blend máximo es ASSUMPTION y debe confirmar campo.",
        ],
        "success_metric": {
            "primary": "reuse_pct_vs_available_lot",
            "constraint": "no_risk_frac_stop_ASSUMPTION_buffer",
            "regulatory": "destination_record_per_lot (Dec. 792/26 Art. 6)",
        },
        "cost_context": cost,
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
        "cost_context": cost,
        "decision_rule": (
            "KnowRise propone destino por lote con la cuenta del canon vigente/ene-2027; "
            "reúsa solo si el neto es positivo (incluye tratamiento y flete); el operador acepta o corrige. "
            "Queda registro de destino (listo para la verificación que anuncia el Decreto 792/26 Art. 6)."
        ),
    }


def list_cases() -> list[dict[str, Any]]:
    """Solo los problemas del pitch: hoy 3% → 10% → 15%."""
    return [
        {
            "id": "c_hoy_3",
            "title": "Hoy ~3%",
            "blurb": "Status quo industria: casi todo a sumidero. Canon vigente se paga en agua fresca.",
            "target_reuse_pct": 3,
            "analog_id": "sim-propio-2025-sumidero",
        },
        {
            "id": "c_pasar_10",
            "title": "Pasar a 10%",
            "blurb": "Meta piloto Neuquén (descuento de canon según prensa). Reusar lotes cercanos; lejos → sumidero.",
            "target_reuse_pct": 10,
            "analog_id": "usa-permian-reuse-20",
        },
        {
            "id": "c_pasar_15",
            "title": "Pasar a 15%",
            "blurb": "Un escalón más: más mezcla/logística, más canon evitado antes de ene-2027.",
            "target_reuse_pct": 15,
            "analog_id": "usa-pareto-style",
        },
    ]


def _proposal_brief(
    *,
    case: dict[str, Any],
    plan: dict[str, Any],
    analogs: list[dict[str, Any]],
    cost: dict[str, Any],
) -> dict[str, Any]:
    """Tarjeta corta para la UI: flujo → histórico → mejora → cómo → resultado."""
    kpi = plan["kpi"]
    assigns = plan["assignments"]
    reuse = [a for a in assigns if a.get("to_type") == "reuse_pad"]
    dispose = [a for a in assigns if a.get("to_type") == "disposal"]
    best_hist = next(
        (a for a in analogs if a.get("id") == case.get("analog_id")),
        analogs[0] if analogs else {},
    )
    vs = kpi.get("vs_hoy_3pct") or {}
    target = float(kpi.get("target_reuse_pct") or case.get("target_reuse_pct") or 10)
    baseline = float(kpi.get("baseline_industry_reuse_pct") or 3)
    net = float(kpi.get("net_saving_usd") or 0)
    net_extra = float(vs.get("net_saving_extra_usd") or 0) if vs else 0.0
    # "Hoy 3%" no es mejora; es el status quo
    if target <= baseline + 0.5:
        improves = False
        improve_label = "Sin mejora · es el status quo (~3%)"
        improve_detail = (
            f"Con ~{kpi['reuse_pct']}% reúso el neto es USD {net:,.0f} "
            "y no alcanza el piloto ≥10% (según prensa)."
        )
    else:
        # nunca "Sí hay mejora" con neto ≤ 0: se muestra el neto real
        improves = net > 0 and net_extra > 0
        improve_label = (
            f"Sí hay mejora · neto +USD {net:,.0f}"
            if improves
            else f"No conviene · neto USD {net:,.0f}"
        )
        bits = [f"neto vs hoy 3%: USD {net_extra:+,.0f}"]
        if kpi.get("meets_pilot_10pct"):
            bits.append("cumple piloto ≥10% (según prensa)")
        bits.append(f"reúso {baseline:.0f}% → {kpi['reuse_pct']}%")
        improve_detail = " · ".join(bits)

    how_lines = [
        f"Reusar {len(reuse)} lote(s) con ahorro neto > 0 en pads con fractura ≤14 d "
        "(mezcla ≤20% ASSUMPTION, calidad B)."
    ]
    for a in reuse[:3]:
        how_lines.append(
            f"{a['from_pad']} → {a['to']}: {a['volume_m3']} m³ · {a['distance_km']} km · "
            f"frac en {a.get('frac_en_dias')} d · neto +USD {a['costs']['net_saving_usd']:,.0f}"
        )
    if len(reuse) > 3:
        how_lines.append(f"… y {len(reuse) - 3} reúso(s) más")
    for a in dispose:
        if a.get("reason") == "flete_se_come_el_ahorro":
            how_lines.append(a["why"])
    how_lines.append(
        f"El resto ({len(dispose)} remanentes, {kpi['disposed_m3']} m³) → sumidero."
    )

    return {
        "flow_trail": [
            {
                "n": 1,
                "title": "Problema",
                "line": f"Pasar de ~{baseline:.0f}% a {target:.0f}% reúso · canon Neuquén vigente",
            },
            {
                "n": 2,
                "title": "Datos",
                "line": (
                    "Adjunto IV REAL · Cap.IV REFERENCE · coords/mapa NQN · "
                    "gasoil+BCRA canon · OSRM-style km · Dec. 792/26"
                ),
            },
            {
                "n": 3,
                "title": "Histórico",
                "line": (
                    f"{best_hist.get('region') or best_hist.get('when') or 'REFERENCE'}: "
                    f"blend ~{best_hist.get('blend_pct', '—')}% · "
                    f"{best_hist.get('distance_km', '—')} km · {best_hist.get('outcome', '—')}"
                ),
            },
            {
                "n": 4,
                "title": "Propuesta",
                "line": f"{len(reuse)} reúso + {len(dispose)} sumidero · meta {target:.0f}%",
            },
        ],
        "history": {
            "id": best_hist.get("id"),
            "summary": best_hist.get("note") or best_hist.get("summary"),
            "blend_pct": best_hist.get("blend_pct"),
            "distance_km": best_hist.get("distance_km"),
            "outcome": best_hist.get("outcome"),
            "source": best_hist.get("source"),
        },
        "improvement": {
            "yes": improves,
            "label": improve_label,
            "detail": improve_detail,
            "meets_pilot_10pct": bool(kpi.get("meets_pilot_10pct")),
            "vs_hoy_3pct_canon_extra_usd": (vs or {}).get("canon_saved_extra_usd"),
            "net_saving_usd": net,
            "vs_hoy_3pct_net_extra_usd": (vs or {}).get("net_saving_extra_usd"),
        },
        "how": how_lines,
        "moves_dispose_flete": [
            {
                "from_pad": a["from_pad"],
                "to": a["to"],
                "to_label": a.get("to_label"),
                "volume_m3": a["volume_m3"],
                "distance_km": a["distance_km"],
                "rejected_to": a["rejected_reuse"]["to"],
                "rejected_distance_km": a["rejected_reuse"]["distance_km"],
                "rejected_net_usd": a["rejected_reuse"]["net_saving_usd"],
            }
            for a in dispose
            if a.get("reason") == "flete_se_come_el_ahorro"
        ],
        "moves_reuse": [
            {
                "from_pad": a["from_pad"],
                "to": a["to"],
                "volume_m3": a["volume_m3"],
                "distance_km": a["distance_km"],
                "frac_en_dias": a.get("frac_en_dias"),
                "blend_pct_on_demand": a.get("blend_pct_on_demand"),
                "canon_saved_usd": (a.get("costs") or {}).get("canon_saved_usd"),
                "treat_usd": (a.get("costs") or {}).get("treat_usd"),
                "haul_usd": (a.get("costs") or {}).get("haul_usd"),
                "net_saving_usd": (a.get("costs") or {}).get("net_saving_usd"),
            }
            for a in reuse
        ],
        "dispose_summary": {
            "n": len(dispose),
            "volume_m3": kpi["disposed_m3"],
        },
        "result": {
            "reuse_pct": kpi["reuse_pct"],
            "target_reuse_pct": target,
            "reused_m3": kpi["reused_m3"],
            "disposed_m3": kpi["disposed_m3"],
            "canon_saved_usd": kpi["canon_saved_usd"],
            "canon_usd_per_m3": cost.get("canon_usd_per_m3_vigente")
            or kpi.get("canon_usd_per_m3_vigente"),
            "meets_pilot_10pct": bool(kpi.get("meets_pilot_10pct")),
            "plan_spend_usd": kpi["plan_spend_usd"],
            "net_saving_usd": net,
        },
    }


def build_demo(case_id: str | None = None) -> dict[str, Any]:
    cases = list_cases()
    case = next((c for c in cases if c["id"] == case_id), cases[0])
    target = float(case.get("target_reuse_pct") or 10)
    flow = build_l13_flow(collaborative=False, target_reuse_pct=target)
    plan = flow["plan"]
    assigns = list(plan["assignments"])
    analogs = (flow.get("steps") or [{}])[2].get("payload", {}).get("items") or []
    # prefer shareable REFERENCE first
    analogs = [a for a in analogs if a.get("shareable", True)] or analogs
    brief = _proposal_brief(
        case=case,
        plan={**plan, "assignments": assigns},
        analogs=analogs,
        cost=flow.get("cost_context") or {},
    )

    return {
        **flow,
        "case": case,
        "cases_available": cases,
        "plan_view": {**plan, "assignments": assigns},
        "proposal_brief": brief,
        "persona": {
            "name": "Mariano",
            "role": "Ingeniero de agua / coordinación de fluidos",
            "context": (
                "Decide destino de cada lote · planilla hoy → KnowRise. "
                "Canon Neuquén subió en julio y vuelve a subir en enero."
            ),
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
    """Paso 5: registro de destino (listo para la verificación que anuncia el Decreto 792/26 Art. 6)."""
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
        "regulatory_frame": (
            "Registro de destino (listo para la verificación que anuncia el Decreto 792/26 Art. 6) "
            "· piloto reúso ≥10% según prensa"
        ),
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
            "titulo": "Registro de destino de agua (demo)",
            "record_id": rid,
            "n_lotes": len(assignments),
            "nota": operator_note,
            "marco": record["regulatory_frame"],
        },
    }
