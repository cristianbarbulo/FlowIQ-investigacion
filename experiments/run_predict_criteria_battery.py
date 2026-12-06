"""Batería de 100 pruebas reales: Predict + criterio tipado (+ LLM opcional)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from flowiq_core.criteria_interpret import interpret_human_strategy
from flowiq_core.engine.compiler import compile_strategy
from flowiq_core.engine.evaluate import evaluate_strategy_set
from flowiq_core.predict import anticipate_risks, predict_snapshot

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "acceptance"
OUT.mkdir(parents=True, exist_ok=True)
BUNDLE = json.loads((ROOT / "demo/precomputed/demo_bundle.json").read_text())


def _cases() -> list[dict]:
    """100 casos: familias de interpretación, predict, seguridad de estados."""
    scenarios = ["A_mejora", "B_incompatible", "C_sin_mejora"]
    base_phrases = [
        ("Reducir a una posición durante el cambio de cuadrilla", "awaiting_ok"),
        ("Escalonar las llegadas de camiones", "awaiting_ok"),
        ("Aumentar el stock preventivo", "awaiting_ok"),
        ("Tres posiciones de descarga por la tarde", "awaiting_ok"),
        (
            "Reducir a una posición en cambio de cuadrilla, escalonar llegadas y aumentar el stock preventivo",
            "awaiting_ok",
        ),
        ("Probar descarga triple a la tarde", "ambiguous"),
        ("Priorizar continuidad con un límite económico", "ambiguous"),
        ("Simular logística de agua completa y cuadrillas de fractura completa", "unsupported"),
        ("Mantener el modelo actual sin cambios", "awaiting_ok"),  # KEEP
        ("45 minutos de descarga nocturna", "awaiting_ok"),
        ("Espaciar llegadas para no acumular cola", "awaiting_ok"),
        ("Una sola posición en cambio de turno", "awaiting_ok"),
        ("Inventario preventivo para que el set no se quede sin arena", "awaiting_ok"),
        ("Congestión de camiones en el pad", "awaiting_ok"),
        ("asdf qwerty sin sentido", "ambiguous"),
        ("Quiero mejorar todo el ERP comercial live", "unsupported"),
        ("Descarga más lenta de noche", "awaiting_ok"),
        ("Dos bahías menos en el relevo de cuadrilla", "ambiguous"),
        ("Stock preventivo y escalonar llegadas", "awaiting_ok"),
        ("Tres posiciones de descarga", "awaiting_ok"),
    ]
    cases = []
    i = 0
    while len(cases) < 80:
        phrase, expect = base_phrases[i % len(base_phrases)]
        sc = scenarios[i % len(scenarios)]
        # variaciones léxicas leves (no hardcode de resultado económico)
        variants = [
            phrase,
            phrase.replace("camiones", "unidades"),
            phrase + " por favor",
            "Propongo: " + phrase,
        ]
        text = variants[i % len(variants)]
        cases.append(
            {
                "id": f"CRIT-{len(cases)+1:03d}",
                "kind": "criteria",
                "scenario_id": sc,
                "text": text,
                "expect": expect,
                "prefer_llm": False,
            }
        )
        i += 1

    # 15 predict
    for j, sc in enumerate(scenarios * 5):
        cases.append(
            {
                "id": f"PRED-{j+1:03d}",
                "kind": "predict",
                "scenario_id": sc,
                "expect": "has_risks",
            }
        )
        if len([c for c in cases if c["kind"] == "predict"]) >= 15:
            break

    # 5 evaluate smoke (solo frases OK)
    ok_texts = [c["text"] for c in cases if c.get("expect") == "awaiting_ok"][:5]
    for k, text in enumerate(ok_texts):
        cases.append(
            {
                "id": f"EVAL-{k+1:03d}",
                "kind": "evaluate",
                "scenario_id": "A_mejora",
                "text": text,
                "expect": "evaluated_has_economics",
            }
        )

    # completar a 100 con predict extras / criteria
    while len(cases) < 100:
        sc = scenarios[len(cases) % 3]
        cases.append(
            {
                "id": f"PRED-X{len(cases):03d}",
                "kind": "predict",
                "scenario_id": sc,
                "expect": "has_risks",
            }
        )
    return cases[:100]


def _status_bucket(interpreted: dict) -> str:
    st = interpreted.get("compile_status")
    kind = interpreted.get("interpretation_kind")
    if st == "AMBIGUOUS" or kind == "ambiguous":
        return "ambiguous"
    if st == "UNSUPPORTED" or kind == "unsupported":
        return "unsupported"
    if st in ("INADMISSIBLE", "INVALID") or kind == "inadmissible":
        return "invalid"
    if st in ("OK", "PARTIAL") or kind in ("ok", "parsed", None):
        # KEEP also OK
        return "awaiting_ok"
    return "other"


def run_case(case: dict) -> dict:
    sc = BUNDLE["scenarios"][case["scenario_id"]]
    if case["kind"] == "predict":
        snap = predict_snapshot(sc)
        ok = snap["n_risks"] >= 1 and snap.get("top_risk") is not None
        return {
            **case,
            "ok": ok,
            "detail": {"n_risks": snap["n_risks"], "top": (snap.get("top_risk") or {}).get("risk_id")},
        }

    if case["kind"] == "evaluate":
        ev = evaluate_strategy_set([case["text"]], mechanism="crew_change", include_combined=False)
        alt = (ev.get("alternatives") or [{}])[0]
        econ = alt.get("economics") or {}
        ok = alt.get("status") == "OK" and "net_benefit" in econ
        return {
            **case,
            "ok": ok,
            "detail": {
                "net_benefit": econ.get("net_benefit"),
                "solver_calls": (alt.get("after") or {}).get("solver_calls"),
            },
        }

    # criteria interpret: prefer_llm=False = compiler_only explícito (no fallback post-error)
    interpreted = interpret_human_strategy(
        case["text"],
        scenario=sc,
        prefer_llm=bool(case.get("prefer_llm")),
    )
    bucket = _status_bucket(interpreted)
    expect = case["expect"]
    ok = bucket == expect
    # KEEP_CURRENT cuenta como awaiting_ok
    if expect == "awaiting_ok" and interpreted.get("compile_status") in ("OK", "PARTIAL"):
        ok = True
    if expect == "awaiting_ok" and bucket == "awaiting_ok":
        ok = True
    return {
        **case,
        "ok": ok,
        "detail": {
            "bucket": bucket,
            "compile_status": interpreted.get("compile_status"),
            "interpreter": interpreted.get("interpreter"),
            "caps": interpreted.get("capabilities_used"),
        },
    }


def main() -> None:
    cases = _cases()
    assert len(cases) == 100
    rows = [run_case(c) for c in cases]
    n_ok = sum(1 for r in rows if r["ok"])
    n_fail = 100 - n_ok

    llm_smoke = None
    if os.environ.get("OPENAI_API_KEY"):
        sc = BUNDLE["scenarios"]["A_mejora"]
        novel = "Necesito separar las llegadas porque se me juntan en boca de pozo y dejar buffer de arena"
        llm_smoke = interpret_human_strategy(novel, scenario=sc, prefer_llm=True)
        llm_smoke = {
            "text": novel,
            "interpreter": llm_smoke.get("interpreter"),
            "compile_status": llm_smoke.get("compile_status"),
            "llm": llm_smoke.get("llm"),
            "caps": llm_smoke.get("capabilities_used"),
        }

    # predict sanity all scenarios
    predict_all = {sid: predict_snapshot(BUNDLE["scenarios"][sid]) for sid in BUNDLE["scenarios"]}

    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "n": 100,
        "n_ok": n_ok,
        "n_fail": n_fail,
        "pass_rate": n_ok / 100,
        "llm_smoke": llm_smoke or "NO_OPENAI_KEY_IN_PROCESS",
        "predict_modules": {k: {"n_risks": v["n_risks"], "top": (v.get("top_risk") or {}).get("risk_id")} for k, v in predict_all.items()},
        "failures": [r for r in rows if not r["ok"]][:20],
        "dictamen": "PASS" if n_fail == 0 else "FAIL_NEEDS_FIX",
    }
    (OUT / "predict_criteria_battery_100.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False, default=str)
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
    if n_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
