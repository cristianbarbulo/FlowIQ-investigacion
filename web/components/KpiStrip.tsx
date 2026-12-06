"use client";

import type { EvaluationRun, ScenarioDetail } from "@/lib/types";
import { num, pct, usd } from "@/lib/format";
import { ClassBadge } from "./ui";

type Tone = "neutral" | "warn" | "ok" | "error";

const TONE: Record<Tone, string> = {
  neutral: "text-slate-900",
  warn: "text-amber-700",
  ok: "text-emerald-700",
  error: "text-red-700",
};

function Chip({
  label,
  value,
  sub,
  cls,
  tone = "neutral",
}: {
  label: string;
  value: string;
  sub: string;
  cls: string;
  tone?: Tone;
}) {
  return (
    <div className="flex min-w-0 flex-1 flex-col justify-center rounded-md border border-slate-200 bg-white px-3 py-1.5">
      <div className="flex items-center justify-between gap-2">
        <span className="truncate text-[10.5px] font-medium uppercase tracking-wider text-slate-500">{label}</span>
        <ClassBadge value={cls} />
      </div>
      <div className="flex items-baseline gap-2">
        <span className={`tnum text-[18px] font-semibold leading-6 ${TONE[tone]}`}>{value}</span>
        <span className="truncate text-[11px] text-slate-500">{sub}</span>
      </div>
    </div>
  );
}

export default function KpiStrip({ detail, evalRun }: { detail: ScenarioDetail | null; evalRun: EvaluationRun | null }) {
  if (!detail) {
    return (
      <div className="flex h-[58px] shrink-0 gap-2 px-3 pt-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="flex-1 animate-pulse rounded-md border border-slate-200 bg-white" />
        ))}
      </div>
    );
  }

  const o = detail.opportunity;
  const econ = evalRun?.economics ?? detail.economics;
  const isCandidate = o.classification === "candidate";
  const validatedGain = econ.net_benefit > 0 && econ.classification === "VALIDATED_EXPERIMENTAL" && isCandidate;
  const s = evalRun?.after ?? detail.after;
  const solverOk = s.last_solver_status === "OPTIMAL" && s.solver_fallback === 0;

  return (
    <div className="flex h-[58px] shrink-0 gap-2 px-3 pt-2">
      <Chip
        label="Desviación observada"
        value={pct(o.deviation, 1)}
        sub={`vs supuesto ${num(detail.belief_before.unload_h, 1)} h`}
        cls="DERIVED"
        tone={isCandidate ? "warn" : "neutral"}
      />
      <Chip
        label="Eventos de descarga"
        value={num(detail.n_unload_events_as_of_tdiag)}
        sub="hasta t diagnóstico"
        cls="SIMULATED"
      />
      <Chip
        label="Calidad de evidencia"
        value={`${num(detail.evidence_quality.score, 2)} / 10`}
        sub="no es probabilidad"
        cls="DERIVED"
      />
      <Chip
        label="Beneficio neto"
        value={usd(econ.net_benefit)}
        sub={!isCandidate ? "sin cambio" : evalRun ? "corrida local · tarifas hip." : "lab · tarifas hip."}
        cls="ASSUMPTION"
        tone={validatedGain ? "ok" : "neutral"}
      />
      <Chip
        label="Optimizador"
        value={s.last_solver_status}
        sub={`${num(s.solver_optimal)}/${num(s.solver_calls)} óptimas · CP-SAT`}
        cls="VALIDATED_EXPERIMENTAL"
        tone={solverOk ? "neutral" : "error"}
      />
    </div>
  );
}
