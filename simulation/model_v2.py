"""Simulador V2 — correcciones de auditoría + unload físico vs creído.

- Sin duración futura de interrupciones en observaciones.
- Pedidos coalescidos; descuenta tránsito y pendientes.
- Ciclo completo de camión (ida + descarga + retorno).
- set_busy vs set_interrupted.
- Trabajo pendiente al horizonte.
- unload_h físico lo define TrueWorld; el planificador usa OperationalBelief.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import simpy

from simulation.world import ObservationLog, OperationalBelief, TrueWorld


@dataclass
class Costs:
    set_idle_usd_per_h: float = 8_000.0
    truck_wait_usd_per_h: float = 80.0
    truck_km_usd: float = 4.0
    reschedule_usd: float = 500.0
    # Penalidad estimada por etapa pendiente: horas_etapa * USD/h set.
    # horas_etapa = 24/stages_per_day = 3 h (ASSUMPTION). NO incluye toneladas.
    # Dimensión: etapas × (h/etapa) × (USD/h) = USD. Ver ECONOMIC_UNIT_VALIDATION.md
    pending_stage_usd: float = 8_000.0 * (24.0 / 8.0)
    implement_change_usd: float = 2_000.0


@dataclass
class Config:
    n_pads: int = 3
    n_sets: int = 3
    n_depots: int = 2
    n_trucks: int = 8
    pad_storage_t: float = 400.0
    depot_storage_t: list[float] = field(default_factory=lambda: [5_000.0, 5_000.0])
    depot_stock0_t: list[float] = field(default_factory=lambda: [3_000.0, 3_000.0])
    pad_stock0_t: float = 250.0
    depot_to_pad_km: list[list[float]] = field(
        default_factory=lambda: [[40.0, 70.0, 110.0], [90.0, 50.0, 35.0]]
    )
    horizon_h: float = 72.0
    costs: Costs = field(default_factory=Costs)
    order_coalesce_t: float = 30.0  # no duplicar si ya hay pendiente ≥ esto


@dataclass
class Disruption:
    set_id: int
    start_h: float
    duration_h: float
    kind: str = "pause"  # pause | delay | advance


@dataclass
class Metrics:
    set_idle_h: float = 0.0
    set_interrupt_h: float = 0.0
    truck_wait_h: float = 0.0
    truck_km: float = 0.0
    deliveries: int = 0
    shortfalls: int = 0
    stages_done: int = 0
    stages_pending: int = 0
    sand_consumed_t: float = 0.0
    sand_delivered_t: float = 0.0
    mass_balance_error_t: float = 0.0
    cost_usd: float = 0.0  # costo efectivamente incurrido (idle+wait+km)
    pending_penalty_usd: float = 0.0  # penalidad estimada por incumplimiento (no cash)
    cost_with_pending_usd: float = 0.0  # incurred + pending penalty
    cost_after_intervention_usd: float = 0.0  # idle+wait+km acumulado desde t_intervention
    inadmissible: int = 0
    mean_obs_unload_h: float = float("nan")
    solver_calls: int = 0
    solver_optimal: int = 0
    solver_feasible: int = 0
    solver_fallback: int = 0
    last_solver_status: str = ""
    t_intervention: float = float("nan")


class SandLogisticsSimV2:
    def __init__(
        self,
        cfg: Config,
        plan: list[dict],
        belief: OperationalBelief,
        true_world: TrueWorld,
        disruptions: list[Disruption] | None = None,
        seed: int = 0,
        policy: Callable[["SandLogisticsSimV2"], None] | None = None,
        belief_change_at: tuple[float, OperationalBelief] | None = None,
    ):
        self.cfg = cfg
        self.plan = plan
        self.belief = belief
        self.true = true_world
        self.disruptions = disruptions or []
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.policy = policy
        # Intervención prospectiva: (t, nuevo_belief). Hasta t se usa belief inicial.
        self.belief_change_at = belief_change_at
        self._belief_switched = False
        self.env = simpy.Environment()
        self.metrics = Metrics()
        self.obs = ObservationLog()
        if belief_change_at is not None:
            self.metrics.t_intervention = float(belief_change_at[0])

        # aplicar overrides del mundo verdadero a la config operativa de recursos
        self.n_trucks = true_world.n_trucks_override or cfg.n_trucks
        self.pad_storage_t = true_world.pad_storage_t or cfg.pad_storage_t
        dist = [[x * true_world.distance_scale for x in row] for row in cfg.depot_to_pad_km]
        self.depot_to_pad_km = dist
        self.depot_stock = [s * true_world.depot_stock_scale for s in cfg.depot_stock0_t]
        self.depot_stock0 = list(self.depot_stock)
        self.pad_stock = [cfg.pad_stock0_t for _ in range(cfg.n_pads)]

        self.trucks = simpy.Resource(self.env, capacity=max(1, self.n_trucks))
        self.depot_locks = [simpy.Resource(self.env, capacity=1) for _ in range(cfg.n_depots)]
        # Capacidad de descarga desde belief (default 2 = comportamiento histórico)
        _slots = max(1, int(getattr(belief, "discharge_positions", 2) or 2))
        self._unload_slot_capacity = _slots
        self.pad_unload_slots = [simpy.Resource(self.env, capacity=_slots) for _ in range(cfg.n_pads)]
        # Holders para reducir capacidad efectiva en ventanas de cuadrilla (SimPy Resource es fija)
        self._slot_holders: list[list] = [[] for _ in range(cfg.n_pads)]
        self.trucks_at_pad = [0 for _ in range(cfg.n_pads)]
        self._last_dispatch_t = -1e9

        self.set_paused_until = {i: 0.0 for i in range(cfg.n_sets)}
        self.set_busy = {i: False for i in range(cfg.n_sets)}  # bombeando etapa
        self.set_interrupted = {i: False for i in range(cfg.n_sets)}
        self.stages_target = {int(j["set_id"]): int(j["stages"]) for j in plan}
        self.stages_done = {int(j["set_id"]): 0 for j in plan}

        self._orders: list[dict] = []
        self._pending_by_pad = [0.0 for _ in range(cfg.n_pads)]
        self._in_transit_to_pad = [0.0 for _ in range(cfg.n_pads)]
        self.sand_in_transit_t = 0.0

    def run(self) -> Metrics:
        for job in self.plan:
            self.env.process(self._run_set(job))
        for d in self.disruptions:
            self.env.process(self._apply_disruption(d))
        if self.policy is not None:
            self.env.process(self._policy_loop())
        self.env.process(self._dispatcher())
        self.env.process(self._snapshot_loop())
        self.env.process(self._crew_capacity_controller())
        self.env.run(until=self.cfg.horizon_h)
        self._finalize()
        return self.metrics

    def _crew_capacity_controller(self):
        """Marca capacidad efectiva por ventana (sin deadlock de Resource).

        La reducción física se aplica en _fulfill: si trucks_at_pad >= posiciones
        permitidas, el camión espera. Evita ocupar slots con requests dummy.
        """
        while self.env.now < self.cfg.horizon_h:
            self._maybe_switch_belief()
            yield self.env.timeout(0.5)

    def effective_discharge_positions(self) -> int:
        self._maybe_switch_belief()
        return int(self.belief.believed_discharge_positions(self.env.now))

    def observations_as_of(self, t_h: float) -> ObservationLog:
        return self.obs.as_of(t_h)

    def believed_cycle_h(self, pad_id: int) -> float:
        """ETA de reposición según la creencia operativa (usa unload creído)."""
        depot = self._choose_depot(pad_id)
        if depot is None:
            travel = 2.0
        else:
            travel = self.depot_to_pad_km[depot][pad_id] / max(self.belief.speed_kmh, 1e-6)
        unload = self.belief.believed_unload_at(self.env.now)
        return self.belief.load_h + travel + unload + travel

    def coverage_gap_t(self, pad_id: int) -> float:
        """Déficit no cubierto por stock + tránsito + pedidos pendientes.

        El buffer crece con el ciclo creído: si unload_h está subestimado, el
        planificador pide tarde y aparece idle logístico.
        """
        stage_h = 24.0 / self.belief.stages_per_day
        safety = float(getattr(self.belief, "inventory_safety_stages", None) or 0.0)
        cong = float(getattr(self.belief, "congestion_per_truck_h", None) or 0.0)
        extra_cycle = cong * max(0, self.trucks_at_pad[pad_id])
        stages_cover = 1.2 + safety + (self.believed_cycle_h(pad_id) + extra_cycle) / max(stage_h, 1e-6)
        need_buffer = stages_cover * self.belief.sand_per_stage_t
        covered = self.pad_stock[pad_id] + self._in_transit_to_pad[pad_id] + self._pending_by_pad[pad_id]
        return max(0.0, need_buffer - covered)

    def request_delivery(self, pad_id: int, amount_t: float, priority: int = 1) -> bool:
        """Coalesce: solo pide lo que falta descontando tránsito y pendientes."""
        gap = self.coverage_gap_t(pad_id)
        ask = min(amount_t, gap)
        if ask < self.cfg.order_coalesce_t:
            return False
        self._orders.append({"pad_id": pad_id, "amount_t": ask, "priority": priority, "t": self.env.now})
        self._pending_by_pad[pad_id] += ask
        return True

    def _maybe_switch_belief(self) -> None:
        if self.belief_change_at is None or self._belief_switched:
            return
        t_sw, new_b = self.belief_change_at
        if self.env.now + 1e-12 >= t_sw:
            self.belief = new_b
            self._belief_switched = True

    def _add_idle(self, hours: float) -> None:
        self.metrics.set_idle_h += hours
        if self.belief_change_at and self.env.now >= self.belief_change_at[0] - 1e-12:
            self.metrics.cost_after_intervention_usd += hours * self.cfg.costs.set_idle_usd_per_h

    def _add_truck_wait(self, hours: float) -> None:
        self.metrics.truck_wait_h += hours
        if self.belief_change_at and self.env.now >= self.belief_change_at[0] - 1e-12:
            self.metrics.cost_after_intervention_usd += hours * self.cfg.costs.truck_wait_usd_per_h

    def _add_truck_km(self, km: float) -> None:
        self.metrics.truck_km += km
        if self.belief_change_at and self.env.now >= self.belief_change_at[0] - 1e-12:
            self.metrics.cost_after_intervention_usd += km * self.cfg.costs.truck_km_usd

    def _policy_loop(self):
        while self.env.now < self.cfg.horizon_h:
            self._maybe_switch_belief()
            self.policy(self)
            yield self.env.timeout(1.0)

    def _snapshot_loop(self):
        while self.env.now < self.cfg.horizon_h:
            self.obs.snapshots.append(
                {
                    "t": self.env.now,
                    "pad_stock": list(self.pad_stock),
                    "depot_stock": list(self.depot_stock),
                    "pending": list(self._pending_by_pad),
                    "in_transit": list(self._in_transit_to_pad),
                    "trucks_at_pad": list(self.trucks_at_pad),
                }
            )
            yield self.env.timeout(6.0)

    def _apply_disruption(self, d: Disruption):
        yield self.env.timeout(d.start_h)
        # al inicio solo se revela el start, no la duración
        self.obs.disruption_starts.append(
            {"t": self.env.now, "set_id": d.set_id, "kind": d.kind}
        )
        if d.kind in ("pause", "delay"):
            until = self.env.now + d.duration_h
            self.set_paused_until[d.set_id] = max(self.set_paused_until[d.set_id], until)
            self.set_interrupted[d.set_id] = True
            self.set_busy[d.set_id] = False
            t0 = self.env.now
            yield self.env.timeout(d.duration_h)
            # tiempo de interrupción del set (no es idle logístico)
            self.metrics.set_interrupt_h += self.env.now - t0
            self.set_interrupted[d.set_id] = self.env.now < self.set_paused_until[d.set_id] - 1e-12
            self.obs.disruption_ends.append(
                {"t": self.env.now, "set_id": d.set_id, "kind": d.kind, "duration_h": d.duration_h}
            )
        elif d.kind == "advance":
            # Adelanto: no crea interrupción; solo limpia pausas futuras residuales.
            self.set_paused_until[d.set_id] = min(self.set_paused_until[d.set_id], self.env.now)
            self.obs.disruption_ends.append(
                {"t": self.env.now, "set_id": d.set_id, "kind": "advance", "duration_h": 0.0}
            )

    def _run_set(self, job: dict):
        set_id = int(job["set_id"])
        pad_id = int(job["pad_id"])
        stages = int(job["stages"])
        start_h = float(job["start_h"])
        stage_h = 24.0 / self.belief.stages_per_day
        need = self.belief.sand_per_stage_t
        yield self.env.timeout(start_h)
        for _ in range(stages):
            # Esperar fin de interrupción (el cómputo de horas está en _apply_disruption).
            while self.env.now < self.set_paused_until[set_id]:
                self.set_interrupted[set_id] = True
                self.set_busy[set_id] = False
                yield self.env.timeout(self.set_paused_until[set_id] - self.env.now)
            self.set_interrupted[set_id] = False
            # falta de arena = idle logístico
            while self.pad_stock[pad_id] + 1e-9 < need:
                self.metrics.shortfalls += 1
                self.set_busy[set_id] = False
                self.request_delivery(pad_id, max(need, self.belief.truck_capacity_t), priority=0)
                t0 = self.env.now
                yield self.env.timeout(0.25)
                self._add_idle(self.env.now - t0)
            self.pad_stock[pad_id] -= need
            self.metrics.sand_consumed_t += need
            if self.pad_stock[pad_id] < -1e-9:
                self.metrics.inadmissible += 1
            self.set_busy[set_id] = True
            yield self.env.timeout(stage_h)
            self.set_busy[set_id] = False
            self.stages_done[set_id] += 1
            self.metrics.stages_done += 1
            if self.coverage_gap_t(pad_id) > 0:
                self.request_delivery(pad_id, 2 * need, priority=1)

    def _dispatcher(self):
        while self.env.now < self.cfg.horizon_h:
            self._maybe_switch_belief()
            if not self._orders:
                yield self.env.timeout(0.25)
                continue
            gap = getattr(self.belief, "stagger_min_gap_h", None)
            if gap and gap > 0:
                wait = (self._last_dispatch_t + float(gap)) - self.env.now
                if wait > 1e-9:
                    yield self.env.timeout(wait)
                    continue
            self._orders.sort(key=lambda o: (o["priority"], o["t"]))
            order = self._orders.pop(0)
            self._last_dispatch_t = self.env.now
            self.env.process(self._fulfill(order))
            yield self.env.timeout(0.05)

    def _fulfill(self, order: dict):
        pad_id = order["pad_id"]
        amount = order["amount_t"]
        # al aceptar el pedido, deja de estar "pendiente de despacho" y pasa a tránsito potencial
        self._pending_by_pad[pad_id] = max(0.0, self._pending_by_pad[pad_id] - amount)
        with self.trucks.request() as req:
            t_wait0 = self.env.now
            yield req
            self._add_truck_wait(self.env.now - t_wait0)
            remaining = amount
            while remaining > 1e-9:
                depot = self._choose_depot(pad_id)
                if depot is None:
                    yield self.env.timeout(0.5)
                    self._add_truck_wait(0.5)
                    depot = self._choose_depot(pad_id)
                    if depot is None:
                        self.metrics.shortfalls += 1
                        # devolver a pendiente lo no despachado
                        self._pending_by_pad[pad_id] += remaining
                        return
                with self.depot_locks[depot].request() as dreq:
                    yield dreq
                    load = min(remaining, self.belief.truck_capacity_t, self.depot_stock[depot])
                    if load <= 1e-9:
                        load = 0.0
                    else:
                        self.depot_stock[depot] -= load
                        self.sand_in_transit_t += load
                        self._in_transit_to_pad[pad_id] += load
                if load <= 1e-9:
                    yield self.env.timeout(0.25)
                    continue
                km = self.depot_to_pad_km[depot][pad_id]
                travel = km / self.belief.speed_kmh
                yield self.env.timeout(self.belief.load_h + travel)
                # espera por capacidad efectiva (cuadrilla / posiciones)
                t_cap0 = self.env.now
                while self.trucks_at_pad[pad_id] >= self.effective_discharge_positions() and self.env.now - t_cap0 < 8:
                    yield self.env.timeout(0.1)
                self._add_truck_wait(self.env.now - t_cap0)
                # descarga en pad
                with self.pad_unload_slots[pad_id].request() as ureq:
                    yield ureq
                    self.trucks_at_pad[pad_id] += 1
                    t_start = self.env.now
                    n_here = self.trucks_at_pad[pad_id]
                    true_u = self.true.true_unload_h(t_start, n_here, self.rng)
                    # espera si pad lleno
                    t0 = self.env.now
                    while self.pad_storage_t - self.pad_stock[pad_id] < 1e-9 and self.env.now - t0 < 6:
                        yield self.env.timeout(0.25)
                    self._add_truck_wait(self.env.now - t0)
                    free = max(0.0, self.pad_storage_t - self.pad_stock[pad_id])
                    delivered = min(load, free)
                    leftover = load - delivered
                    yield self.env.timeout(true_u)
                    self.pad_stock[pad_id] += delivered
                    self._in_transit_to_pad[pad_id] = max(0.0, self._in_transit_to_pad[pad_id] - load)
                    self.sand_in_transit_t -= delivered
                    if leftover > 1e-9:
                        self.sand_in_transit_t -= leftover
                    if self.pad_stock[pad_id] > self.pad_storage_t + 1e-6:
                        self.metrics.inadmissible += 1
                    self.metrics.sand_delivered_t += delivered
                    self.metrics.deliveries += 1
                    self.obs.unload_events.append(
                        {
                            "t_start": t_start,
                            "t_end": self.env.now,
                            "duration_h": true_u,
                            "pad_id": pad_id,
                            "trucks_at_pad": n_here,
                            "delivered_t": delivered,
                            # el planificador creía:
                            "believed_unload_h": self.belief.unload_h,
                        }
                    )
                    self.trucks_at_pad[pad_id] -= 1
                # retorno al depósito (ciclo completo)
                if leftover > 1e-9:
                    yield self.env.timeout(travel)
                    with self.depot_locks[depot].request() as dreq2:
                        yield dreq2
                        self.depot_stock[depot] += leftover
                else:
                    yield self.env.timeout(travel)
                self._add_truck_km(km * 2)
                remaining -= load

    def _choose_depot(self, pad_id: int) -> int | None:
        candidates = [i for i, s in enumerate(self.depot_stock) if s > 1.0]
        if not candidates:
            return None
        return min(candidates, key=lambda i: self.depot_to_pad_km[i][pad_id])

    def _finalize(self):
        pending = 0
        for sid, target in self.stages_target.items():
            left = max(0, target - self.stages_done.get(sid, 0))
            pending += left
        self.metrics.stages_pending = pending
        c = self.cfg.costs
        self.metrics.cost_usd = (
            self.metrics.set_idle_h * c.set_idle_usd_per_h
            + self.metrics.truck_wait_h * c.truck_wait_usd_per_h
            + self.metrics.truck_km * c.truck_km_usd
        )
        self.metrics.pending_penalty_usd = pending * c.pending_stage_usd
        self.metrics.cost_with_pending_usd = (
            self.metrics.cost_usd + self.metrics.pending_penalty_usd
        )
        # Si no hubo intervención, el costo "después" es el total incurrido
        if not (self.belief_change_at and self.metrics.t_intervention == self.metrics.t_intervention):
            self.metrics.cost_after_intervention_usd = self.metrics.cost_usd
        durs = [e["duration_h"] for e in self.obs.unload_events]
        self.metrics.mean_obs_unload_h = float(np.mean(durs)) if durs else float("nan")
        initial = self.cfg.pad_stock0_t * self.cfg.n_pads + sum(self.depot_stock0)
        final = (
            sum(self.pad_stock)
            + sum(self.depot_stock)
            + self.metrics.sand_consumed_t
            + self.sand_in_transit_t
        )
        self.metrics.mass_balance_error_t = abs(initial - final)


def default_plan(stages: int = 12) -> list[dict]:
    return [
        {"set_id": 0, "pad_id": 0, "stages": stages, "start_h": 0.0},
        {"set_id": 1, "pad_id": 1, "stages": stages, "start_h": 4.0},
        {"set_id": 2, "pad_id": 2, "stages": max(6, stages - 2), "start_h": 8.0},
    ]


def policy_rolling(sim: SandLogisticsSimV2) -> None:
    need = sim.belief.sand_per_stage_t
    for job in sim.plan:
        sid, pad = int(job["set_id"]), int(job["pad_id"])
        if sim.set_interrupted.get(sid):
            continue
        if sim.stages_done.get(sid, 0) >= sim.stages_target.get(sid, 0):
            continue
        if sim.coverage_gap_t(pad) > 0:
            sim.request_delivery(pad, 2 * need, priority=0 if sim.pad_stock[pad] < need else 1)


def policy_ortools(sim: SandLogisticsSimV2) -> None:
    """Política V3: OR-Tools CP-SAT decide viajes depósito→pad; mismos costos/restricciones.

    Todos los métodos A–F usan este planner. Solo cambia OperationalBelief.
    """
    from optimization.cpsat_planner import plan_depot_pad_loads

    deficits = [sim.coverage_gap_t(p) for p in range(sim.cfg.n_pads)]
    if sum(deficits) < sim.cfg.order_coalesce_t:
        return
    plan = plan_depot_pad_loads(
        deficits_t=deficits,
        depot_stock_t=list(sim.depot_stock),
        distance_km=sim.depot_to_pad_km,
        truck_capacity_t=sim.belief.truck_capacity_t,
        n_trucks=sim.n_trucks,
        time_limit_s=0.5,
    )
    sim.metrics.solver_calls += 1
    sim.metrics.last_solver_status = plan.status
    if plan.status == "OPTIMAL":
        sim.metrics.solver_optimal += 1
    elif plan.status == "FEASIBLE":
        sim.metrics.solver_feasible += 1

    if plan.status not in ("OPTIMAL", "FEASIBLE") or not plan.assignments:
        sim.metrics.solver_fallback += 1
        policy_rolling(sim)
        return

    for a in plan.assignments:
        pad = int(a["pad"])
        tons = float(a["tons"])
        need = sim.belief.sand_per_stage_t
        priority = 0 if sim.pad_stock[pad] < need else 1
        sim.request_delivery(pad, tons, priority=priority)
