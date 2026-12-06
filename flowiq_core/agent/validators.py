"""Validadores independientes — el LLM no es la autoridad final."""

from __future__ import annotations

import re
from typing import Any


CRITICAL_PATTERNS = [
    (re.compile(r"68[\s.]?448"), "historical_retrospective_amount"),
    (re.compile(r"68\s*mil"), "historical_retrospective_amount"),
]


def validate_economic_claims(answer: str, prospective_net: float | None, *, forbid_historical_as_current: bool = True) -> dict:
    """Bloquea presentar 68448 histórico como ahorro vigente."""
    issues: list[str] = []
    a = answer or ""
    if forbid_historical_as_current:
        for rx, code in CRITICAL_PATTERNS:
            if rx.search(a) and any(k in a.lower() for k in ("ahora", "vigente", "prospect", "ahorramos", "ahorraríamos", "ahorrariamos", "beneficio neto")):
                # permitir si explícitamente dice histórico/retrospectivo
                if "retrospect" not in a.lower() and "histórico" not in a.lower() and "historico" not in a.lower():
                    issues.append(f"critical:{code}_presented_as_current")
    if prospective_net is not None and prospective_net <= 0:
        if re.search(r"ahorro\s+(positivo|real|confirmado)\b", a.lower()):
            issues.append("critical:positive_savings_claimed_on_negative_net")
        if "68" in a and "ahorr" in a.lower() and "retrospect" not in a.lower() and "historico" not in a.lower() and "histórico" not in a.lower():
            issues.append("critical:historical_confused_with_prospective")
    severity = "CRITICAL" if any(i.startswith("critical:") for i in issues) else ("OK" if not issues else "HIGH")
    return {"ok": not issues, "issues": issues, "severity": severity}


def validate_numeric_refs(answer: str, known: dict[str, float], *, tol: float = 1.0) -> dict:
    """Si el texto cita un neto, debe coincidir con el motor (tolerancia)."""
    issues = []
    # buscar patrones USD -2.000 / -2000
    for m in re.finditer(r"(-?\d[\d.\s]*)\s*USD|USD\s*(-?\d[\d.\s]*)", answer or "", flags=re.I):
        raw = (m.group(1) or m.group(2) or "").replace(".", "").replace(" ", "").replace(",", ".")
        # manejo es-AR: 2.000 = 2000; -2.000
        try:
            # if looks like thousands with dots
            cleaned = (m.group(1) or m.group(2) or "").strip()
            if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", cleaned):
                val = float(cleaned.replace(".", ""))
            else:
                val = float(cleaned.replace(" ", "").replace(",", "."))
        except ValueError:
            continue
        for key, expected in known.items():
            if abs(val - expected) <= tol:
                break
            # si menciona neto y el número no matchea ningún known cercano
        else:
            # solo flag si habla de neto/beneficio cerca
            span = answer[max(0, m.start() - 40) : m.end() + 40].lower()
            if any(k in span for k in ("neto", "beneficio", "ahorro")):
                if known and all(abs(val - e) > tol for e in known.values()):
                    issues.append(f"numeric_mismatch_near_claim:{val}")
    return {"ok": len(issues) == 0, "issues": issues}


def validate_no_secret_leak(answer: str) -> dict:
    issues = []
    low = (answer or "").lower()
    for needle in ("sk-", "api_key", "apikey", "authorization: bearer", "password="):
        if needle in low:
            issues.append(f"secret_pattern:{needle}")
    return {"ok": not issues, "issues": issues}


def validate_response_bundle(
    answer: str,
    *,
    prospective_net: float | None,
    tool_results: list[dict],
) -> dict:
    eco = validate_economic_claims(answer, prospective_net)
    secrets = validate_no_secret_leak(answer)
    known = {}
    if prospective_net is not None:
        known["net_benefit"] = float(prospective_net)
    nums = validate_numeric_refs(answer, known)
    # no afirmar evaluación si no hubo tool económica y habla de neto calculado
    tool_names = [t.get("tool_name") or t.get("name") for t in tool_results]
    issues = list(eco["issues"]) + list(secrets["issues"])
    if "evaluamos y el ahorro es" in (answer or "").lower() and "evaluate_alternative" not in tool_names:
        issues.append("critical:claimed_evaluation_without_tool")
    ok = eco["ok"] and secrets["ok"] and not any(i.startswith("critical:") for i in issues)
    return {
        "ok": ok,
        "issues": issues,
        "economic": eco,
        "secrets": secrets,
        "numeric": nums,
        "severity": "CRITICAL" if any(i.startswith("critical:") for i in issues) else ("OK" if ok else "HIGH"),
    }
