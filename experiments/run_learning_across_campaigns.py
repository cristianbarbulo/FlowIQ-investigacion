"""P1 — Aprendizaje entre campañas (protocolo: LEARNING_ACROSS_CAMPAIGNS_PROTOCOL.md).

Cada campaña es una simulación NUEVA desde t=0 (72 h). El aprendizaje es solo el
belief inicial que el método construye con el historial AUTORIZADO de campañas
previas del mismo método. Mismo planner OR-Tools (policy_ortools) para A–F.

No escribe en results/v3 ni sobrescribe artefactos históricos.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
import warnings
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from flowiq_core.experience import Experience, ExperienceMemory, applicability  # noqa: E402
from flowiq_core.improvement import (  # noqa: E402
    apply_opportunity,
    diagnose_events,
    diagnose_flowiq,
    diagnose_oracle,
    diagnose_statistical,
    diagnose_structured,
)
from simulation.model_v2 import Config, Disruption, SandLogisticsSimV2, default_plan, policy_ortools  # noqa: E402
from simulation.world import ObservationLog, OperationalBelief, TrueWorld  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "final"
CHARTS = ROOT / "charts" / "v3"

# ---------------------------------------------------------------- parámetros CONGELADOS
SEED_BASE = 20261206 + 50_000
N_SEEDS = 12
N_CAMPAIGNS = 10
T_DIAG = 36.0
HORIZON_H = 72.0
IMPLEMENT_USD = 2_000.0
MIN_SUPPORT = 2  # experiencias mínimas del mismo kind para usar prior de memoria
MIN_SHARE = 0.5  # proporción mínima del kind dominante
MAE_VALID_H = 0.20  # validación de experiencia / prior contra evidencia propia
REVERT_MARGIN_H = 0.05
METHODS = ["A_original", "B_statistical", "C_events", "D_structured", "E_flowiq", "F_oracle"]
TRAITS = ["shift_slow", "congestion", "crew_change"]  # familia recurrente del sitio
WRONG_FAMILIES = ["shift_slow", "congestion", "crew_change"]
NUISANCE_ALT = ["few_trucks", "far", "low_stock"]
NEEDS_CHANGE = {"shift_slow", "congestion", "crew_change"}
B0 = OperationalBelief(unload_h=0.5)


# ---------------------------------------------------------------- generación de campañas
def _truth(family: str, rng: np.random.Generator, uid: int) -> tuple[TrueWorld, str]:
    """TrueWorld + material. Parámetros con jitter por campaña (independiente del método)."""
    if family == "shift_slow":
        return TrueWorld("shift_slow", shift_unload_h=float(rng.uniform(1.0, 1.4)), label_family="wrong_assumption", seed=uid), "sand"
    if family == "congestion":
        return TrueWorld("congestion", congestion_per_truck_h=float(rng.uniform(0.28, 0.45)), label_family="wrong_assumption", seed=uid), "sand"
    if family == "crew_change":
        s = float(rng.uniform(22.0, 30.0))
        return (
            TrueWorld("crew_change", crew_window=(s, s + 4.0), crew_unload_h=float(rng.uniform(1.6, 2.0)), label_family="wrong_assumption", seed=uid),
            "sand",
        )
    if family == "adequate_fixed":
        return TrueWorld("fixed", label_family="adequate", seed=uid), "sand"
    if family == "adequate_noise":
        return TrueWorld("noise", noise_sd=0.04, label_family="adequate", seed=uid), "sand"
    if family == "few_trucks":
        return TrueWorld("few_trucks", n_trucks_override=int(rng.integers(3, 5)), label_family="alt_cause", seed=uid), "sand"
    if family == "far":
        return TrueWorld("far", distance_scale=float(rng.uniform(1.4, 1.8)), label_family="alt_cause", seed=uid), "sand"
    if family == "low_stock":
        return TrueWorld("low_stock", depot_stock_scale=float(rng.uniform(0.25, 0.4)), label_family="alt_cause", seed=uid), "sand"
    if family == "incompatible_material":
        # material distinto (water): física de descarga correcta = belief inicial
        return TrueWorld("fixed", label_family="adequate", seed=uid), "water"
    raise ValueError(family)


def campaign_sequence(seed_idx: int) -> list[str]:
    """Secuencia congelada: C1 = trait; C2..N = barajado de multiset fijo (ver protocolo)."""
    rng = np.random.default_rng(SEED_BASE + 7919 * seed_idx)
    trait = TRAITS[seed_idx % len(TRAITS)]
    other_wrong = [f for f in WRONG_FAMILIES if f != trait]
    rest = [trait] * 4 + [
        "adequate_fixed",
        "adequate_noise",
        "incompatible_material",
        str(rng.choice(NUISANCE_ALT)),
        str(rng.choice(other_wrong)),
    ]
    rng.shuffle(rest)
    seq = [trait] + [str(x) for x in rest]
    return seq[:N_CAMPAIGNS]


def build_campaign(seed_idx: int, k: int, family: str) -> dict:
    rng = np.random.default_rng(SEED_BASE + 104_729 * seed_idx + 31 * k)
    uid = SEED_BASE + 1000 * seed_idx + k
    tw, material = _truth(family, rng, uid)
    disruptions = [
        Disruption(
            set_id=int(rng.integers(0, 3)),
            start_h=float(rng.uniform(18.0, 26.0)),
            duration_h=float(rng.uniform(3.0, 5.0)),
            kind="pause",
        )
    ]
    return {
        "uid": uid,
        "seed_idx": seed_idx,
        "k": k,
        "family": family,
        "material": material,
        "cfg": Config(horizon_h=HORIZON_H, n_trucks=8),
        "true_world": tw,  # SOLO evaluador / oráculo F
        "disruptions": disruptions,
        "needs_change": tw.mechanism in NEEDS_CHANGE,
    }


# ---------------------------------------------------------------- utilidades belief
def bkey(b: OperationalBelief) -> tuple:
    return (round(b.unload_h, 3), None if b.unload_night_h is None else round(b.unload_night_h, 3))


def apply_replace(b: OperationalBelief, opp) -> OperationalBelief:
    """Un cambio diagnosticado reemplaza el modelo de descarga completo (día/noche incluidos)."""
    nb = apply_opportunity(b, opp)
    if opp.proposed_change and "unload_night_h" not in opp.proposed_change:
        nb.unload_night_h = None
    return nb


def parse_decision(decision: str) -> dict:
    out: dict = {}
    for part in decision.split(";"):
        part = part.strip()
        try:
            if part.startswith("unload_h="):
                out["unload_h"] = float(part.split("=", 1)[1])
            elif part.startswith("unload_night_h="):
                out["unload_night_h"] = float(part.split("=", 1)[1])
        except ValueError:
            pass
    return out


def decision_str(change: dict) -> str:
    if not change or "unload_h" not in change:
        return "keep"
    s = f"unload_h={change['unload_h']}"
    if change.get("unload_night_h") is not None:
        s += f";unload_night_h={change['unload_night_h']}"
    return s


def mae_vs_obs(b: OperationalBelief, obs: ObservationLog) -> float:
    ev = obs.unload_events
    if not ev:
        return float("nan")
    return float(np.mean([abs(e["duration_h"] - b.believed_unload_at(e["t_start"])) for e in ev]))


def pool_obs(history: list[dict], material: str | None = None) -> ObservationLog:
    events: list[dict] = []
    for h in history:
        if material is None or h["material"] == material:
            events.extend(h["obs"].unload_events)
    return ObservationLog(unload_events=events)


# ---------------------------------------------------------------- simulación con caché por campaña
@dataclass
class SimRes:
    m: object
    obs: ObservationLog
    wall: float


def run_sim(camp: dict, b_start: OperationalBelief, b_post: OperationalBelief | None, cache: dict) -> SimRes:
    key = (bkey(b_start), None if b_post is None else bkey(b_post))
    if key in cache:
        return cache[key]
    t0 = time.perf_counter()
    sim = SandLogisticsSimV2(
        camp["cfg"],
        default_plan(12),
        b_start,
        camp["true_world"],
        camp["disruptions"],
        seed=camp["uid"],
        policy=policy_ortools,
        belief_change_at=(T_DIAG, b_post) if b_post is not None else None,
    )
    m = sim.run()
    res = SimRes(m=m, obs=sim.obs, wall=time.perf_counter() - t0)
    cache[key] = res
    return res


# ---------------------------------------------------------------- estado por método
class MethodState:
    def __init__(self, name: str):
        self.name = name
        self.history: list[dict] = []  # solo campañas ya terminadas (autorizado)
        self.memory = ExperienceMemory()  # D/E: memoria de proceso (no toca results/v3)


def _view_validated(mem: ExperienceMemory) -> ExperienceMemory:
    v = ExperienceMemory()
    v.items = [e for e in mem.items if "unvalidated" not in e.tags]
    return v


def memory_prior(mem: ExperienceMemory, material: str, use_filter: bool) -> tuple[OperationalBelief | None, str]:
    """Prior de inicio de campaña desde memoria. D y E: mismo corpus, voto y desempate.

    Solo difiere `use_filter` (E): applicability() del motor + descartar experiencias sin validar.
    """
    items = list(mem.items)
    if use_filter:
        cur = {
            "material": material,
            "duration_h": 0.0,
            "depot_stock_total": 9999,
            "min_stock_required": 1,
            "pad_storage_t": 400.0,
        }
        items = [e for e in items if applicability(e, cur)[0] and "unvalidated" not in e.tags and "obsolete" not in e.tags]
    if not items:
        return None, "no_experiences"
    counts: dict[str, list[int]] = {}
    for i, e in enumerate(items):
        counts.setdefault(e.context.get("kind", "?"), []).append(i)
    best = max(counts, key=lambda kd: (len(counts[kd]), counts[kd][-1]))
    support = len(counts[best])
    share = support / len(items)
    if support < MIN_SUPPORT or share < MIN_SHARE:
        return None, f"weak_consensus:{best}:{support}/{len(items)}"
    if best == "modelo_adecuado":
        return None, "consensus_adequate"
    e = items[counts[best][-1]]
    parsed = parse_decision(e.decision)
    if "unload_h" not in parsed:
        return None, "consensus_keep"
    return (
        OperationalBelief(unload_h=parsed["unload_h"], unload_night_h=parsed.get("unload_night_h"), notes=f"prior:{e.id}"),
        f"prior:{best}:{support}/{len(items)}:{e.id}",
    )


def start_belief(method: str, st: MethodState, camp: dict) -> tuple[OperationalBelief, str]:
    if method == "A_original":
        return B0, "none"
    if method == "F_oracle":
        opp = diagnose_oracle(camp["true_world"].mechanism, B0)
        return apply_replace(B0, opp), "oracle_true_world"
    if not st.history:
        return B0, "no_history"
    if method in ("B_statistical", "C_events"):
        pooled = pool_obs(st.history)
        opp = diagnose_statistical(pooled, B0) if method == "B_statistical" else diagnose_events(pooled, B0)
        if not opp.proposed_change:
            return B0, f"pooled:{opp.classification}"
        return apply_replace(B0, opp), f"pooled:{opp.classification}:{','.join(opp.hypotheses)}"
    if method == "D_structured":
        b, why = memory_prior(st.memory, camp["material"], use_filter=False)
        return (b or B0), why
    if method == "E_flowiq":
        b, why = memory_prior(st.memory, camp["material"], use_filter=True)
        return (b or B0), why
    raise ValueError(method)


def incampaign_belief(method: str, st: MethodState, camp: dict, obs: ObservationLog, b_start: OperationalBelief) -> tuple[OperationalBelief, str]:
    """Diagnóstico en t_diag con datos de la campaña actual (as_of). A y F no cambian."""
    if method in ("A_original", "F_oracle"):
        return b_start, "fixed"
    if method == "B_statistical":
        opp = diagnose_statistical(obs, b_start)
    elif method == "C_events":
        opp = diagnose_events(obs, b_start)
    elif method == "D_structured":
        opp = diagnose_structured(obs, b_start, st.memory)
        if opp.related_experiences:
            for e in st.memory.items:
                if e.id == opp.related_experiences[0]:
                    parsed = parse_decision(e.decision)
                    if parsed:
                        opp.proposed_change = {**opp.proposed_change, **parsed, "from_experience": e.id}
                    break
    elif method == "E_flowiq":
        opp = diagnose_flowiq(obs, b_start, _view_validated(st.memory), current_overrides={"material": camp["material"]})
        if opp.related_experiences and opp.proposed_change:
            for e in st.memory.items:
                if e.id == opp.related_experiences[0]:
                    parsed = parse_decision(e.decision)
                    if parsed and "unload_h" in opp.proposed_change:
                        opp.proposed_change = {**opp.proposed_change, **parsed}
                    break
    else:
        raise ValueError(method)
    b_post = apply_replace(b_start, opp)
    why = opp.classification
    # R-E3: E revalida el prior contra evidencia propia (sin true world)
    if method == "E_flowiq" and bkey(b_start) != bkey(B0) and bkey(b_post) == bkey(b_start):
        m_prior, m_b0 = mae_vs_obs(b_start, obs), mae_vs_obs(B0, obs)
        if np.isfinite(m_prior) and np.isfinite(m_b0) and m_prior > MAE_VALID_H and m_prior > m_b0 + REVERT_MARGIN_H:
            b_post = B0
            why += "|revert_prior_failed_validation"
    return b_post, why


def store_experience(method: str, st: MethodState, camp: dict, final: SimRes, cost_phys: float) -> None:
    """D/E guardan la lección post-campaña (evidencia completa de la campaña terminada)."""
    if method not in ("D_structured", "E_flowiq"):
        return
    opp = diagnose_events(final.obs, B0)
    if opp.classification == "insufficient":
        return
    change = opp.proposed_change
    belief_lesson = apply_replace(B0, opp) if change else B0
    mae = mae_vs_obs(belief_lesson, final.obs)
    tags = [] if (np.isfinite(mae) and mae <= MAE_VALID_H) else ["unvalidated"]
    st.memory.add(
        Experience(
            id=f"{method}_s{camp['seed_idx']}_c{camp['k']}",
            org="site",
            problem_type="unload_calibration",
            context={
                "kind": (opp.hypotheses or ["unknown"])[0] if change else "modelo_adecuado",
                "duration_h": abs(opp.deviation) if np.isfinite(opp.deviation) else 0.5,
                "n_active_sets": 3,
                "material": camp["material"],
                "min_pad_storage_t": 0,
            },
            missing_info=[],
            decision=decision_str({"unload_h": belief_lesson.unload_h, "unload_night_h": belief_lesson.unload_night_h}) if change else "keep",
            policy="update_unload",
            expected={},
            observed={"cost_usd": cost_phys, "inadmissible": int(final.m.inadmissible)},
            constraints={},
            evidence_level="simulated",
            model_version="p1",
            tags=tags,
        )
    )


# ---------------------------------------------------------------- evaluador (solo ve true world)
def oracle_belief(camp: dict) -> OperationalBelief:
    return apply_replace(B0, diagnose_oracle(camp["true_world"].mechanism, B0))


def prior_matches_truth(b_start: OperationalBelief, camp: dict) -> bool:
    o = oracle_belief(camp)
    if o.unload_night_h is not None:
        return b_start.unload_night_h is not None and abs(b_start.unload_h - o.unload_h) <= 0.15 and abs(b_start.unload_night_h - o.unload_night_h) <= 0.3
    return b_start.unload_night_h is None and abs(b_start.unload_h - o.unload_h) <= 0.15


# ---------------------------------------------------------------- bucle principal
def run_all(n_seeds: int, n_campaigns: int, verbose: bool = True) -> list[dict]:
    global N_CAMPAIGNS
    N_CAMPAIGNS = n_campaigns
    rows: list[dict] = []
    for s in range(n_seeds):
        seq = campaign_sequence(s)
        states = {m: MethodState(m) for m in METHODS}
        for k, family in enumerate(seq, start=1):
            camp = build_campaign(s, k, family)
            cache: dict = {}
            per_method: dict[str, dict] = {}
            for method in METHODS:
                st = states[method]
                assert all(h["campaign_id"] < k for h in st.history)  # regla no-futuro
                t0 = time.perf_counter()
                b_start, prior_why = start_belief(method, st, camp)
                r0 = run_sim(camp, b_start, None, cache)
                b_post, post_why = incampaign_belief(method, st, camp, r0.obs.as_of(T_DIAG), b_start)
                t_diag_wall = time.perf_counter() - t0
                final = r0 if bkey(b_post) == bkey(b_start) else run_sim(camp, b_start, b_post, cache)
                m = final.m
                prior_applied = bkey(b_start) != bkey(B0)
                impl = IMPLEMENT_USD * (int(prior_applied) + int(bkey(b_post) != bkey(b_start)))
                if method == "F_oracle":
                    impl = IMPLEMENT_USD * int(prior_applied)
                changed_final = bkey(b_post) != bkey(B0)
                cost_phys = m.cost_with_pending_usd
                match = prior_matches_truth(b_start, camp) if prior_applied else False
                per_method[method] = {
                    "campaign_id": k,
                    "seed": s,
                    "method": method,
                    "family": family,
                    "cost_with_pending": cost_phys + impl,
                    "implement_cost": impl,
                    "stages_done": m.stages_done,
                    "stages_pending": m.stages_pending,
                    "set_interrupt_h": round(m.set_interrupt_h, 4),
                    "false_positive": int((changed_final or prior_applied) and not camp["needs_change"] and method != "A_original"),
                    "correct_reuse": int(prior_applied and match and method != "F_oracle"),
                    "incorrect_reuse": int(prior_applied and not match and method != "F_oracle"),
                    "solver_calls": m.solver_calls,
                    "wall_s": 0.0,
                    "_phys": cost_phys,
                    # extras de trazabilidad
                    "label_family": camp["true_world"].label_family,
                    "material": camp["material"],
                    "prior_unload_h": b_start.unload_h,
                    "prior_unload_night_h": "" if b_start.unload_night_h is None else b_start.unload_night_h,
                    "prior_source": prior_why,
                    "final_unload_h": b_post.unload_h,
                    "final_unload_night_h": "" if b_post.unload_night_h is None else b_post.unload_night_h,
                    "incampaign": post_why,
                    "inadmissible": int(m.inadmissible),
                }
                # wall_s = tiempo de la corrida final atribuible + diagnóstico (la corrida observe es prefijo de la final)
                per_method[method]["wall_s"] = round(final.wall + t_diag_wall, 4)
                store_experience(method, st, camp, final, cost_phys)
                st.history.append({"campaign_id": k, "material": camp["material"], "obs": final.obs})
            a_cost = per_method["A_original"]["cost_with_pending"]
            a_phys = per_method["A_original"]["_phys"]
            for method in METHODS:
                r = per_method[method]
                r["marginal_memory_benefit_vs_A"] = round(a_cost - r["cost_with_pending"], 2)
                r["learning_cost"] = round(r["implement_cost"] + max(0.0, r["_phys"] - a_phys), 2)
                r.pop("_phys")
                r["cost_with_pending"] = round(r["cost_with_pending"], 2)
                rows.append(r)
            if verbose:
                print(
                    f"seed {s} C{k:02d} {family:22s} "
                    + " ".join(f"{m[0]}={per_method[m]['cost_with_pending']/1e6:.3f}" for m in METHODS),
                    flush=True,
                )
    return rows


# ---------------------------------------------------------------- análisis
def boot_ci(x: np.ndarray, rng: np.random.Generator, n: int = 5000) -> tuple[float, float]:
    if len(x) == 0:
        return float("nan"), float("nan")
    b = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    lo, hi = np.quantile(b, [0.025, 0.975])
    return float(lo), float(hi)


def summarize(rows: list[dict], n_seeds: int, n_campaigns: int) -> dict:
    rng = np.random.default_rng(SEED_BASE)
    seeds = sorted({r["seed"] for r in rows})

    def cost(method: str, s: int, k: int) -> float:
        return next(r["cost_with_pending"] for r in rows if r["method"] == method and r["seed"] == s and r["campaign_id"] == k)

    cum = {m: np.zeros((len(seeds), n_campaigns)) for m in METHODS}
    for m in METHODS:
        for i, s in enumerate(seeds):
            cum[m][i] = np.cumsum([cost(m, s, k) for k in range(1, n_campaigns + 1)])

    per_method = {}
    for m in METHODS:
        sub = [r for r in rows if r["method"] == m]
        per_method[m] = {
            "total_cost_mean_per_seed": float(cum[m][:, -1].mean()),
            "mean_cost_per_campaign": float(np.mean([r["cost_with_pending"] for r in sub])),
            "cum_cost_mean_by_campaign": [float(v) for v in cum[m].mean(axis=0)],
            "false_positive_rate_overall": float(np.mean([r["false_positive"] for r in sub])),
            "false_positive_rate_non_wrong_families": float(
                np.mean([r["false_positive"] for r in sub if r["label_family"] != "wrong_assumption"])
            ),
            "correct_reuse_n": int(sum(r["correct_reuse"] for r in sub)),
            "incorrect_reuse_n": int(sum(r["incorrect_reuse"] for r in sub)),
            "mean_implement_cost": float(np.mean([r["implement_cost"] for r in sub])),
            "mean_learning_cost": float(np.mean([r["learning_cost"] for r in sub])),
            "mean_solver_calls": float(np.mean([r["solver_calls"] for r in sub])),
            "mean_wall_s": float(np.mean([r["wall_s"] for r in sub])),
            "mean_stages_pending": float(np.mean([r["stages_pending"] for r in sub])),
        }

    def paired(m1: str, m2: str, k_from: int) -> dict:
        """delta = coste(m1) - coste(m2); negativo = m1 mejor. Bootstrap por seed (cluster)."""
        per_seed = np.array(
            [sum(cost(m1, s, k) - cost(m2, s, k) for k in range(k_from, n_campaigns + 1)) for s in seeds]
        )
        base = np.array([sum(cost(m2, s, k) for k in range(k_from, n_campaigns + 1)) for s in seeds])
        lo, hi = boot_ci(per_seed, rng)
        camp_deltas = np.array(
            [cost(m1, s, k) - cost(m2, s, k) for s in seeds for k in range(k_from, n_campaigns + 1)]
        )
        return {
            "k_from": k_from,
            "mean_seed_total_delta_usd": float(per_seed.mean()),
            "pct_vs_ref": float(per_seed.sum() / base.sum()),
            "boot95_seed_total": [lo, hi],
            "m1_better_in_n_seeds": int((per_seed < 0).sum()),
            "n_seeds": len(seeds),
            "mean_campaign_delta_usd": float(camp_deltas.mean()),
            "m1_better_in_n_campaigns": int((camp_deltas < 0).sum()),
            "m1_worse_in_n_campaigns": int((camp_deltas > 0).sum()),
            "m1_equal_in_n_campaigns": int((camp_deltas == 0).sum()),
            "n_campaigns": int(len(camp_deltas)),
            "significant_better": bool(hi < 0),
            "significant_worse": bool(lo > 0),
        }

    pairs = {}
    for m1, m2 in [
        ("E_flowiq", "A_original"),
        ("E_flowiq", "B_statistical"),
        ("E_flowiq", "C_events"),
        ("E_flowiq", "D_structured"),
        ("B_statistical", "A_original"),
        ("C_events", "A_original"),
        ("D_structured", "A_original"),
        ("F_oracle", "A_original"),
        ("E_flowiq", "F_oracle"),
    ]:
        for kf in (1, 2):
            pairs[f"{m1}_vs_{m2}__from_k{kf}"] = paired(m1, m2, kf)

    families = sorted({r["family"] for r in rows})
    by_family = {}
    for f in families:
        by_family[f] = {}
        for m in METHODS:
            sub = [r for r in rows if r["family"] == f and r["method"] == m and r["campaign_id"] >= 2]
            if sub:
                by_family[f][m] = {
                    "n": len(sub),
                    "mean_cost": float(np.mean([r["cost_with_pending"] for r in sub])),
                    "mean_benefit_vs_A": float(np.mean([r["marginal_memory_benefit_vs_A"] for r in sub])),
                    "false_positive_rate": float(np.mean([r["false_positive"] for r in sub])),
                }

    benefit_by_k = {
        m: [
            float(np.mean([r["marginal_memory_benefit_vs_A"] for r in rows if r["method"] == m and r["campaign_id"] == k]))
            for k in range(1, n_campaigns + 1)
        ]
        for m in METHODS
    }

    # negativos preservados: peores campañas de E vs A, B, C
    e_rows = [r for r in rows if r["method"] == "E_flowiq"]
    worst = []
    for r in e_rows:
        s, k = r["seed"], r["campaign_id"]
        worst.append(
            {
                "seed": s,
                "campaign_id": k,
                "family": r["family"],
                "E_minus_A": round(r["cost_with_pending"] - cost("A_original", s, k), 2),
                "E_minus_B": round(r["cost_with_pending"] - cost("B_statistical", s, k), 2),
                "E_minus_C": round(r["cost_with_pending"] - cost("C_events", s, k), 2),
                "prior_source": r["prior_source"],
                "incampaign": r["incampaign"],
            }
        )
    worst_vs_A = sorted(worst, key=lambda d: d["E_minus_A"], reverse=True)[:8]
    worst_vs_best_ref = sorted(worst, key=lambda d: max(d["E_minus_B"], d["E_minus_C"]), reverse=True)[:8]

    eB, eC = pairs["E_flowiq_vs_B_statistical__from_k2"], pairs["E_flowiq_vs_C_events__from_k2"]
    eA = pairs["E_flowiq_vs_A_original__from_k2"]
    verdict = {
        "E_beats_A_from_k2_significant": eA["significant_better"],
        "E_beats_B_from_k2_significant": eB["significant_better"],
        "E_beats_C_from_k2_significant": eC["significant_better"],
        "E_beats_B_and_C_significant": bool(eB["significant_better"] and eC["significant_better"]),
        "E_mean_delta_vs_B_from_k2_usd": eB["mean_seed_total_delta_usd"],
        "E_mean_delta_vs_C_from_k2_usd": eC["mean_seed_total_delta_usd"],
        "E_mean_delta_vs_A_from_k2_usd": eA["mean_seed_total_delta_usd"],
        "note": "delta = coste(E) - coste(ref); negativo favorece a E. Significativo = IC95 bootstrap por seed enteramente <0.",
    }
    return {
        "protocol": "LEARNING_ACROSS_CAMPAIGNS_PROTOCOL.md",
        "config": {
            "seeds": len(seeds),
            "campaigns_per_seed": n_campaigns,
            "t_diag_h": T_DIAG,
            "horizon_h": HORIZON_H,
            "seed_base": SEED_BASE,
            "sequences": {str(s): campaign_sequence(s) for s in seeds},
            "planner": "policy_ortools (CP-SAT) para A-F",
            "memory": "ExperienceMemory en memoria de proceso; results/v3 no tocado",
        },
        "per_method": per_method,
        "paired": pairs,
        "by_family_k_ge_2": by_family,
        "mean_benefit_vs_A_by_campaign_index": benefit_by_k,
        "negatives_E_worst_vs_A": worst_vs_A,
        "negatives_E_worst_vs_best_of_B_C": worst_vs_best_ref,
        "verdict": verdict,
    }


def plot(summary: dict, rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    seeds = sorted({r["seed"] for r in rows})
    n = summary["config"]["campaigns_per_seed"]
    ks = np.arange(1, n + 1)
    colors = {
        "A_original": "#7A736A",
        "B_statistical": "#B9770E",
        "C_events": "#1B4F72",
        "D_structured": "#8E44AD",
        "E_flowiq": "#2F6F4E",
        "F_oracle": "#999999",
    }

    def cum_seed(m: str) -> np.ndarray:
        out = []
        for s in seeds:
            out.append(
                np.cumsum(
                    [next(r["cost_with_pending"] for r in rows if r["method"] == m and r["seed"] == s and r["campaign_id"] == k) for k in ks]
                )
            )
        return np.array(out)

    cums = {m: cum_seed(m) for m in METHODS}
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    ax = axes[0]
    for m in METHODS:
        ax.plot(ks, cums[m].mean(axis=0) / 1e6, marker="o", ms=3, lw=1.6, ls="--" if m == "F_oracle" else "-", color=colors[m], label=m)
    ax.set_xlabel("Campaña (índice dentro de la secuencia)")
    ax.set_ylabel("Costo acumulado medio por seed (M USD hip.)")
    ax.set_title(f"Costo acumulado (media de {len(seeds)} seeds)")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[1]
    for m in ("B_statistical", "C_events", "D_structured", "E_flowiq", "F_oracle"):
        d = cums["A_original"] - cums[m]  # ahorro vs A
        mu = d.mean(axis=0) / 1e3
        se = d.std(axis=0, ddof=1) / np.sqrt(len(seeds)) / 1e3 if len(seeds) > 1 else np.zeros_like(mu)
        ax.plot(ks, mu, marker="o", ms=3, lw=1.6, ls="--" if m == "F_oracle" else "-", color=colors[m], label=m)
        if m == "E_flowiq":
            ax.fill_between(ks, mu - 1.96 * se, mu + 1.96 * se, color=colors[m], alpha=0.15)
    ax.axhline(0.0, color="k", lw=0.6)
    ax.set_xlabel("Campaña")
    ax.set_ylabel("Ahorro acumulado vs A (K USD hip.; <0 = peor que A)")
    ax.set_title("Beneficio acumulado vs A (banda ±1.96 SE solo E)")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    required = [
        "campaign_id", "seed", "method", "family", "cost_with_pending", "implement_cost", "stages_done",
        "stages_pending", "set_interrupt_h", "false_positive", "correct_reuse", "incorrect_reuse",
        "solver_calls", "wall_s", "marginal_memory_benefit_vs_A", "learning_cost",
    ]
    extras = [k for k in rows[0].keys() if k not in required]
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=required + extras)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=N_SEEDS)
    ap.add_argument("--campaigns", type=int, default=N_CAMPAIGNS)
    ap.add_argument("--tag", default="", help="sufijo de salida para pruebas (no usar en corrida oficial)")
    args = ap.parse_args()
    warnings.filterwarnings("ignore", category=RuntimeWarning)  # corrcoef con durations constantes (motor V3)
    t0 = time.perf_counter()
    rows = run_all(args.seeds, args.campaigns)
    summary = summarize(rows, args.seeds, args.campaigns)
    summary["total_wall_s"] = round(time.perf_counter() - t0, 2)
    write_csv(OUT / f"learning_across_campaigns{args.tag}.csv", rows)
    (OUT / f"learning_across_campaigns_summary{args.tag}.json").write_text(json.dumps(summary, indent=2))
    plot(summary, rows, CHARTS / f"learning_across_campaigns{args.tag}.png")
    print(json.dumps({"verdict": summary["verdict"], "total_wall_s": summary["total_wall_s"]}, indent=2))
    for m in METHODS:
        pm = summary["per_method"][m]
        print(
            f"{m:14s} total/seed={pm['total_cost_mean_per_seed']/1e6:8.4f}M  fp={pm['false_positive_rate_overall']:.2f}  "
            f"ok={pm['correct_reuse_n']} bad={pm['incorrect_reuse_n']}  learn$={pm['mean_learning_cost']:.0f}  wall={pm['mean_wall_s']:.2f}s"
        )


if __name__ == "__main__":
    main()
