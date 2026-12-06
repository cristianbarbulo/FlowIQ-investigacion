"""Planificador OR-Tools CP-SAT — se ejecuta realmente en cada llamada de política.

Asigna cargas enteros depósito→pad minimizando km·viajes, sujeto a stock,
déficits y presupuesto de flota. No inventa costos económicos con LLM.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ortools.sat.python import cp_model


@dataclass
class PlanResult:
    status: str  # OPTIMAL | FEASIBLE | INFEASIBLE | UNKNOWN | TIME_LIMIT
    assignments: list[dict] = field(default_factory=list)
    objective_km: float = float("nan")
    wall_time_s: float = 0.0
    solver_name: str = "CP-SAT"
    gap: float | None = None
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "assignments": self.assignments,
            "objective_km": self.objective_km,
            "wall_time_s": self.wall_time_s,
            "solver_name": self.solver_name,
            "gap": self.gap,
            "notes": self.notes,
        }


_STATUS = {
    cp_model.OPTIMAL: "OPTIMAL",
    cp_model.FEASIBLE: "FEASIBLE",
    cp_model.INFEASIBLE: "INFEASIBLE",
    cp_model.MODEL_INVALID: "UNKNOWN",
    cp_model.UNKNOWN: "UNKNOWN",
}


def plan_depot_pad_loads(
    deficits_t: list[float],
    depot_stock_t: list[float],
    distance_km: list[list[float]],
    truck_capacity_t: float,
    n_trucks: int,
    time_limit_s: float = 2.0,
) -> PlanResult:
    """Resuelve asignación entera de viajes. Si no hay demanda, retorna OPTIMAL vacío."""
    n_depots = len(depot_stock_t)
    n_pads = len(deficits_t)
    if n_depots == 0 or n_pads == 0 or truck_capacity_t <= 0:
        return PlanResult(status="INFEASIBLE", notes="dimensiones inválidas")

    total_need = sum(max(0.0, d) for d in deficits_t)
    if total_need < 1.0:
        return PlanResult(status="OPTIMAL", assignments=[], objective_km=0.0, notes="sin déficit")

    # unidades: viajes enteros; capacidad en kg enteros para CP-SAT
    scale = 10  # 0.1 t
    cap = max(1, int(round(truck_capacity_t * scale)))
    stocks = [max(0, int(round(s * scale))) for s in depot_stock_t]
    needs = [max(0, int(round(max(0.0, d) * scale))) for d in deficits_t]
    max_trips_dp = max(1, n_trucks * 3)
    fleet_budget = max(1, n_trucks * 4)

    model = cp_model.CpModel()
    x = {}
    for d in range(n_depots):
        for p in range(n_pads):
            x[d, p] = model.NewIntVar(0, max_trips_dp, f"x_{d}_{p}")

    for d in range(n_depots):
        model.Add(sum(x[d, p] * cap for p in range(n_pads)) <= stocks[d])

    # cobertura blanda: cubrir al menos min(need, stock total) por pad vía objetivo auxiliar
    total_stock = sum(stocks)
    for p in range(n_pads):
        cover_target = min(needs[p], total_stock)
        # permitir subcobertura; penalizar en objetivo
        delivered = model.NewIntVar(0, cover_target + cap, f"del_{p}")
        model.Add(delivered == sum(x[d, p] * cap for d in range(n_depots)))
        short = model.NewIntVar(0, cover_target, f"short_{p}")
        model.Add(short >= cover_target - delivered)
        x[("short", p)] = short  # type: ignore[index]

    model.Add(sum(x[d, p] for d in range(n_depots) for p in range(n_pads)) <= fleet_budget)

    # objetivo: km*viajes + gran penalización por shortfall (equivale a maximizar cobertura)
    km_terms = []
    for d in range(n_depots):
        for p in range(n_pads):
            km_i = max(1, int(round(distance_km[d][p])))
            km_terms.append(x[d, p] * km_i)
    short_pen = []
    for p in range(n_pads):
        short_pen.append(x[("short", p)] * 10_000)  # type: ignore[index]
    model.Minimize(sum(km_terms) + sum(short_pen))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit_s)
    solver.parameters.num_search_workers = 1
    status_code = solver.Solve(model)
    status = _STATUS.get(status_code, "UNKNOWN")
    if status_code == cp_model.UNKNOWN and solver.WallTime() >= time_limit_s - 1e-6:
        status = "TIME_LIMIT"

    if status not in ("OPTIMAL", "FEASIBLE"):
        return PlanResult(
            status=status,
            wall_time_s=float(solver.WallTime()),
            notes="sin solución factible; caller puede caer a heurística",
        )

    assignments = []
    for d in range(n_depots):
        for p in range(n_pads):
            loads = int(solver.Value(x[d, p]))
            if loads > 0:
                assignments.append(
                    {
                        "depot": d,
                        "pad": p,
                        "loads": loads,
                        "tons": loads * truck_capacity_t,
                    }
                )
    return PlanResult(
        status=status,
        assignments=assignments,
        objective_km=float(solver.ObjectiveValue()),
        wall_time_s=float(solver.WallTime()),
        notes="cp-sat",
    )
