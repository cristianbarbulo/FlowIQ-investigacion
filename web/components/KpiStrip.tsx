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
    <div className="flex min-w-0 flex-1 flex-col justify-center rounded-lg border border-slate-200/90 bg-white/95 px-3 py-2 shadow-[0_1px_0_rgba(15,23,42,0.04)]">
      <div className="flex items-center justify-between gap-2">
        <span className="truncate text-[10px] font-semibold uppercase tracking-[0.08em] text-slate-500">{label}</span>
        <ClassBadge value={cls} />
      </div>
      <div className="mt-0.5 flex items-baseline gap-2">
        <span className={`tnum text-[20px] font-semibold leading-6 ${TONE[tone]}`}>{value}</span>
        <span className="truncate text-[11px] text-slate-500">{sub}</span>
      </div>
    </div>
  );
}

export default function KpiStrip({ detail, evalRun }: { detail: ScenarioDetail | null; evalRun: EvaluationRun | null }) {
  if (!detail) {
    return (
      <div className="flex h-[64px] shrink-0 gap-2 px-4 pt-3">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="flex-1 animate-pulse rounded-lg border border-slate-200 bg-white" />
        ))}
      </div>
    );
  }

  const o = detail.opportunity;
  const econ = evalRun?.economics ?? detail.economics;
  const isCandidate = o.classification === "candidate";
  const validated = econ.classification === "VALIDATED_EXPERIMENTAL";
  const net = Number(econ.net_benefit);
  const hasEval = Boolean(evalRun) || validated;
  const horizon = econ.replay_mode || detail.evaluation_horizon || "prospectivo";

  return (
    <div className="flex shrink-0 flex-col gap-1.5 px-4 pt-3">
      <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
        <span className="rounded-full bg-petrol-900/90 px-2 py-0.5 font-medium text-white">
          Horizonte: {String(horizon).includes("prospect") ? "prospectivo (t diagnóstico)" : horizon}
        </span>
        <span>Costos ASSUMPTION · no campo</span>
        {detail.economics_claim_source && (
          <span className="tech-detail">Claim UI: {detail.economics_claim_source}</span>
        )}
      </div>
      <div className="flex min-w-0 gap-2 overflow-x-auto pb-0.5">
        <Chip
          label="Desviación operativa"
          value={pct(o.deviation, 1)}
          sub={`vs supuesto ${num(detail.belief_before.unload_h, 1)} h`}
          cls="DERIVED"
          tone={isCandidate ? "warn" : "neutral"}
        />
        <Chip
          label="Desempeño"
          value={`${num(detail.after?.stages_done ?? detail.before.stages_done)} et.`}
          sub={`${num(detail.after?.stages_pending ?? detail.before.stages_pending)} pendientes`}
          cls="SIMULATED"
        />
        <Chip
          label="Calidad de evidencia"
          value={`${num(detail.evidence_quality.score, 2)} / 10`}
          sub={`${num(detail.n_unload_events_as_of_tdiag)} eventos`}
          cls="DERIVED"
        />
        <Chip
          label="Beneficio neto evaluado"
          value={hasEval ? usd(net) : "—"}
          sub={
            !hasEval
              ? "sin evaluación"
              : !isCandidate
                ? "sin cambio propuesto"
                : net > 0
                  ? "prospectivo · validado lab"
                  : "prospectivo · no justifica cambio"
          }
          cls="ASSUMPTION"
          tone={!hasEval ? "neutral" : net > 0 && isCandidate ? "ok" : net < 0 && isCandidate ? "warn" : "neutral"}
        />
      </div>
    </div>
  );
}
