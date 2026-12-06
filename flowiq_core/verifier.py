"""Verificador independiente — no depende del LLM ni del diagnóstico."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class VerificationResult:
    feasible: bool
    violations: list[str] = field(default_factory=list)
    checks: dict[str, bool] = field(default_factory=dict)
    recomputed_cost_usd: float | None = None
    recomputed_pending_penalty_usd: float | None = None

    def to_dict(self) -> dict:
        return {
            "feasible": self.feasible,
            "violations": self.violations,
            "checks": self.checks,
            "recomputed_cost_usd": self.recomputed_cost_usd,
            "recomputed_pending_penalty_usd": self.recomputed_pending_penalty_usd,
        }


def verify_metrics(
    metrics: dict,
    *,
    set_idle_usd_per_h: float = 8_000.0,
    truck_wait_usd_per_h: float = 80.0,
    truck_km_usd: float = 4.0,
    pending_stage_usd: float = 24_000.0,
    tol: float = 1.0,
) -> VerificationResult:
    violations: list[str] = []
    checks: dict[str, bool] = {}

    inad = int(metrics.get("inadmissible", 0))
    checks["no_inadmissible"] = inad == 0
    if inad > 0:
        violations.append(f"inadmissible={inad}")

    mass = float(metrics.get("mass_error_t", 0.0))
    checks["mass_balance"] = mass <= 1.0
    if mass > 1.0:
        violations.append(f"mass_error_t={mass}")

    incurred = (
        float(metrics.get("set_idle_h", 0)) * set_idle_usd_per_h
        + float(metrics.get("truck_wait_h", 0)) * truck_wait_usd_per_h
        + float(metrics.get("truck_km", 0)) * truck_km_usd
    )
    reported = float(metrics.get("cost_usd", 0))
    checks["cost_recompute"] = abs(incurred - reported) <= tol
    if not checks["cost_recompute"]:
        violations.append(f"cost_mismatch reported={reported} recomputed={incurred}")

    pending = int(metrics.get("stages_pending", 0))
    pen = pending * pending_stage_usd
    reported_pen = float(metrics.get("pending_penalty_usd", pen))
    checks["pending_penalty_recompute"] = abs(pen - reported_pen) <= tol

    total = incurred + pen
    reported_total = float(metrics.get("cost_with_pending_usd", total))
    # permitir implement_cost extra en total reportado
    checks["total_ge_incurred"] = reported_total + 1e-6 >= reported

    ok = len(violations) == 0 and all(
        checks[k] for k in ("no_inadmissible", "mass_balance", "cost_recompute")
    )
    return VerificationResult(
        feasible=ok,
        violations=violations,
        checks=checks,
        recomputed_cost_usd=incurred,
        recomputed_pending_penalty_usd=pen,
    )
