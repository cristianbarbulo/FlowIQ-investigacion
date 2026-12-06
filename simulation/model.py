"""Simulador de eventos discretos — abastecimiento de arena a sets de fractura.

Independiente del optimizador y de FlowIQ. Unidades: horas, toneladas, km, USD hipotéticos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import simpy


@dataclass
class Costs:
    set_idle_usd_per_h: float = 8_000.0
    truck_wait_usd_per_h: float = 80.0
    truck_km_usd: float = 4.0
    reschedule_usd: float = 500.0


@dataclass
class Config:
    n_pads: int = 3
    n_sets: int = 3
    n_depots: int = 2
    n_trucks: int = 8
    truck_capacity_t: float = 30.0
    sand_per_stage_t: float = 232.0
    stages_per_day: float = 8.0  # ASSUMPTION productivo
    pad_storage_t: float = 400.0
    depot_storage_t: list[float] = field(default_factory=lambda: [5_000.0, 5_000.0])
    depot_stock0_t: list[float] = field(default_factory=lambda: [3_000.0, 3_000.0])
    pad_stock0_t: float = 250.0
    depot_to_pad_km: list[list[float]] = field(
        default_factory=lambda: [
            [40.0, 70.0, 110.0],
            [90.0, 50.0, 35.0],
        ]
    )
    load_h: float = 0.75
    unload_h: float = 0.5
    speed_kmh: float = 40.0
    horizon_h: float = 72.0
    costs: Costs = field(default_factory=Costs)


@dataclass
class Disruption:
    set_id: int
    start_h: float
    duration_h: float
    kind: str = "delay"  # delay | advance | pause


@dataclass
class Metrics:
    set_idle_h: float = 0.0
    truck_wait_h: float = 0.0
    truck_km: float = 0.0
    deliveries: int = 0
    shortfalls: int = 0
    reschedules: int = 0
    sand_consumed_t: float = 0.0
    sand_delivered_t: float = 0.0
    mass_balance_error_t: float = 0.0
    cost_usd: float = 0.0
    inadmissible: int = 0
    events: list[dict] = field(default_factory=list)


class SandLogisticsSim:
    """Modelo mínimo verificable: sets consumen arena; camiones reponen desde depósitos."""

    def __init__(
        self,
        cfg: Config,
        plan: list[dict],
        disruptions: list[Disruption] | None = None,
        seed: int = 0,
        policy: Callable[["SandLogisticsSim"], None] | None = None,
    ):
        self.cfg = cfg
        self.plan = plan  # [{set_id, pad_id, stages, start_h}]
        self.disruptions = disruptions or []
        self.seed = seed
        self.policy = policy
        self.env = simpy.Environment()
        self.metrics = Metrics()
        self.pad_stock = [cfg.pad_stock0_t for _ in range(cfg.n_pads)]
        self.depot_stock = list(cfg.depot_stock0_t)
        self.trucks = simpy.Resource(self.env, capacity=cfg.n_trucks)
        # Un lock por depósito evita que dos camiones descuenten el mismo stock.
        self.depot_locks = [simpy.Resource(self.env, capacity=1) for _ in range(cfg.n_depots)]
        self.set_paused_until = {i: 0.0 for i in range(cfg.n_sets)}
        self.set_active = {i: False for i in range(cfg.n_sets)}
        self._orders: list[dict] = []
        self.sand_in_transit_t = 0.0
        self._open = True

    def run(self) -> Metrics:
        for job in self.plan:
            self.env.process(self._run_set(job))
        for d in self.disruptions:
            self.env.process(self._apply_disruption(d))
        if self.policy is not None:
            self.env.process(self._policy_loop())
        self.env.process(self._dispatcher())
        self.env.run(until=self.cfg.horizon_h)
        self._finalize_cost()
        return self.metrics

    def request_delivery(self, pad_id: int, amount_t: float, priority: int = 1) -> None:
        self._orders.append(
            {
                "pad_id": pad_id,
                "amount_t": amount_t,
                "priority": priority,
                "t": self.env.now,
            }
        )
        self.metrics.reschedules += 0  # noop marker for clarity

    def _policy_loop(self):
        while self.env.now < self.cfg.horizon_h:
            self.policy(self)
            yield self.env.timeout(1.0)

    def _apply_disruption(self, d: Disruption):
        yield self.env.timeout(d.start_h)
        if d.kind == "pause":
            self.set_paused_until[d.set_id] = max(self.set_paused_until[d.set_id], self.env.now + d.duration_h)
            self.metrics.events.append({"t": self.env.now, "type": "pause", "set_id": d.set_id, "h": d.duration_h})
        elif d.kind == "delay":
            self.set_paused_until[d.set_id] = max(self.set_paused_until[d.set_id], self.env.now + d.duration_h)
            self.metrics.events.append({"t": self.env.now, "type": "delay", "set_id": d.set_id, "h": d.duration_h})
        elif d.kind == "advance":
            # Adelanto: reduce la pausa futura; el set puede empezar antes si el plan lo permite.
            self.set_paused_until[d.set_id] = min(self.set_paused_until[d.set_id], self.env.now)
            self.metrics.events.append({"t": self.env.now, "type": "advance", "set_id": d.set_id, "h": d.duration_h})

    def _run_set(self, job: dict):
        set_id = int(job["set_id"])
        pad_id = int(job["pad_id"])
        stages = int(job["stages"])
        start_h = float(job["start_h"])
        stage_h = 24.0 / self.cfg.stages_per_day
        need_t = self.cfg.sand_per_stage_t
        yield self.env.timeout(start_h)
        self.set_active[set_id] = True
        for s in range(stages):
            # Esperar si hay pausa/demora.
            while self.env.now < self.set_paused_until[set_id]:
                wait = self.set_paused_until[set_id] - self.env.now
                yield self.env.timeout(wait)
            # Consumo: si no hay stock, el set espera (idle atribuible a logística).
            while self.pad_stock[pad_id] + 1e-9 < need_t:
                self.metrics.shortfalls += 1
                # pedir reposición urgente
                self.request_delivery(pad_id, max(need_t, self.cfg.truck_capacity_t), priority=0)
                t0 = self.env.now
                yield self.env.timeout(0.25)
                self.metrics.set_idle_h += self.env.now - t0
            self.pad_stock[pad_id] -= need_t
            self.metrics.sand_consumed_t += need_t
            if self.pad_stock[pad_id] < 0:
                self.metrics.inadmissible += 1
            yield self.env.timeout(stage_h)
            # reposición preventiva si stock < 1.5 etapas
            if self.pad_stock[pad_id] < 1.5 * need_t:
                self.request_delivery(pad_id, 2 * need_t, priority=1)
        self.set_active[set_id] = False

    def _dispatcher(self):
        while self.env.now < self.cfg.horizon_h:
            if not self._orders:
                yield self.env.timeout(0.25)
                continue
            self._orders.sort(key=lambda o: (o["priority"], o["t"]))
            order = self._orders.pop(0)
            self.env.process(self._fulfill(order))
            yield self.env.timeout(0.05)

    def _fulfill(self, order: dict):
        pad_id = order["pad_id"]
        amount = order["amount_t"]
        with self.trucks.request() as req:
            t_wait0 = self.env.now
            yield req
            self.metrics.truck_wait_h += self.env.now - t_wait0
            remaining = amount
            while remaining > 1e-9:
                # elegir depósito con stock
                depot = self._choose_depot(pad_id)
                if depot is None:
                    # sin stock en depósitos: espera y reintenta
                    yield self.env.timeout(0.5)
                    self.metrics.truck_wait_h += 0.5
                    depot = self._choose_depot(pad_id)
                    if depot is None:
                        self.metrics.shortfalls += 1
                        return
                with self.depot_locks[depot].request() as dreq:
                    yield dreq
                    load = min(remaining, self.cfg.truck_capacity_t, self.depot_stock[depot])
                    if load <= 1e-9:
                        load = 0.0
                    else:
                        self.depot_stock[depot] -= load
                        self.sand_in_transit_t += load
                        if self.depot_stock[depot] < -1e-6:
                            self.metrics.inadmissible += 1
                if load <= 1e-9:
                    yield self.env.timeout(0.25)
                    continue
                km = self.cfg.depot_to_pad_km[depot][pad_id]
                travel = km / self.cfg.speed_kmh
                yield self.env.timeout(self.cfg.load_h + travel)
                # espera de descarga si el pad está lleno
                t0 = self.env.now
                while self.cfg.pad_storage_t - self.pad_stock[pad_id] < 1e-9 and self.env.now - t0 < 6:
                    yield self.env.timeout(0.25)
                self.metrics.truck_wait_h += self.env.now - t0
                free = max(0.0, self.cfg.pad_storage_t - self.pad_stock[pad_id])
                delivered = min(load, free)
                leftover = load - delivered
                self.pad_stock[pad_id] += delivered
                self.sand_in_transit_t -= delivered
                if self.pad_stock[pad_id] > self.cfg.pad_storage_t + 1e-6:
                    self.metrics.inadmissible += 1
                yield self.env.timeout(self.cfg.unload_h)
                self.metrics.sand_delivered_t += delivered
                self.metrics.truck_km += km * 2
                self.metrics.deliveries += 1
                if leftover > 1e-9:
                    with self.depot_locks[depot].request() as dreq2:
                        yield dreq2
                        self.depot_stock[depot] += leftover
                        self.sand_in_transit_t -= leftover
                    yield self.env.timeout(travel)
                remaining -= load

    def _choose_depot(self, pad_id: int) -> int | None:
        candidates = [i for i, s in enumerate(self.depot_stock) if s > 1.0]
        if not candidates:
            return None
        return min(candidates, key=lambda i: self.cfg.depot_to_pad_km[i][pad_id])

    def _finalize_cost(self):
        c = self.cfg.costs
        self.metrics.cost_usd = (
            self.metrics.set_idle_h * c.set_idle_usd_per_h
            + self.metrics.truck_wait_h * c.truck_wait_usd_per_h
            + self.metrics.truck_km * c.truck_km_usd
            + self.metrics.reschedules * c.reschedule_usd
        )
        # Conservación global: stock0 pads+depósitos = stocks finales + consumido + en tránsito
        initial = self.cfg.pad_stock0_t * self.cfg.n_pads + sum(self.cfg.depot_stock0_t)
        final = sum(self.pad_stock) + sum(self.depot_stock) + self.metrics.sand_consumed_t + self.sand_in_transit_t
        self.metrics.mass_balance_error_t = abs(initial - final)


def default_plan(cfg: Config) -> list[dict]:
    return [
        {"set_id": 0, "pad_id": 0, "stages": 16, "start_h": 0.0},
        {"set_id": 1, "pad_id": 1, "stages": 16, "start_h": 6.0},
        {"set_id": 2, "pad_id": 2, "stages": 12, "start_h": 12.0},
    ]
