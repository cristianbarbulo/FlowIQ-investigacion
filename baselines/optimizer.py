"""Optimización de despacho al momento de una excepción (OR-Tools CP-SAT / asignación)."""

from __future__ import annotations

from ortools.linear_solver import pywraplp


def allocate_trucks(
    deficits_t: list[float],
    depot_stock_t: list[float],
    distance_km: list[list[float]],
    truck_capacity_t: float,
    n_trucks: int,
) -> list[dict]:
    """Asigna viajes depósito→pad minimizando km*viajes sujetos a cubrir déficits y stock.

    Retorna lista de {depot, pad, loads}. Si el solver falla, retorna heurística greedy.
    """
    n_depots = len(depot_stock_t)
    n_pads = len(deficits_t)
    max_loads = max(1, n_trucks * 3)

    solver = pywraplp.Solver.CreateSolver("CBC")
    if solver is None:
        return _greedy(deficits_t, depot_stock_t, distance_km, truck_capacity_t)

    x = {}
    for d in range(n_depots):
        for p in range(n_pads):
            x[d, p] = solver.IntVar(0, max_loads, f"x_{d}_{p}")

    # stock
    for d in range(n_depots):
        solver.Add(
            sum(x[d, p] * truck_capacity_t for p in range(n_pads)) <= depot_stock_t[d] + 1e-6
        )
    # cobertura (puede ser incompleta si no hay stock)
    for p in range(n_pads):
        solver.Add(sum(x[d, p] * truck_capacity_t for d in range(n_depots)) >= min(deficits_t[p], sum(depot_stock_t)))

    # flota
    solver.Add(sum(x[d, p] for d in range(n_depots) for p in range(n_pads)) <= n_trucks * 4)

    solver.Minimize(
        sum(x[d, p] * distance_km[d][p] for d in range(n_depots) for p in range(n_pads))
    )
    status = solver.Solve()
    if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        return _greedy(deficits_t, depot_stock_t, distance_km, truck_capacity_t)

    out = []
    for d in range(n_depots):
        for p in range(n_pads):
            loads = int(x[d, p].solution_value())
            if loads > 0:
                out.append({"depot": d, "pad": p, "loads": loads})
    return out


def _greedy(deficits, stocks, dist, cap):
    stocks = list(stocks)
    deficits = list(deficits)
    out = []
    for p, need in enumerate(deficits):
        while need > 1e-6 and any(s > 1 for s in stocks):
            d = min(range(len(stocks)), key=lambda i: dist[i][p] if stocks[i] > 1 else 1e18)
            if stocks[d] <= 1:
                break
            load = min(cap, stocks[d], need)
            stocks[d] -= load
            need -= load
            out.append({"depot": d, "pad": p, "loads": 1, "partial_t": load})
    return out
