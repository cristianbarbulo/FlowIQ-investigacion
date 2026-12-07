"use client";

import { useEffect, useState } from "react";
import type {
  DecisionAction,
  DecisionResult,
  EvaluationPrecomputed,
  EvaluationRun,
  Experience,
  RunMetrics,
  ScenarioDetail,
} from "@/lib/types";
import {
  DECISIONS,
  DECISION_LABEL,
  HYPOTHESIS,
  OPP_CLASS,
  REJECT_REASON,
  VALIDATION_STATE,
  reasonLabel,
} from "@/lib/labels";
import { hours, num, pct, signed, usd } from "@/lib/format";
import { api } from "@/lib/api";
import UnloadChart from "./UnloadChart";
import { Block, Button, ClassBadge, Dot, ErrorNote, KV, Panel, PanelHeader, Spinner } from "./ui";

function StepLabel({ n, title }: { n: string; title: string }) {
  return (
    <div className="mb-1 flex items-baseline gap-2">
      <span className="font-mono text-[10px] font-semibold tracking-wide text-petrol-800">{n}</span>
      <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-700">{title}</span>
    </div>
  );
}

type ExpStatus = { ok: boolean; selected: boolean; why: string };

function experienceStatus(e: Experience, reasons: string[]): ExpStatus {
  const rej = reasons.find((r) => r.startsWith(`reject:${e.id}:`));
  if (rej) return { ok: false, selected: false, why: rej.split(":")[2] ?? "rechazada" };
  const selected = reasons.includes(`selected:${e.id}`);
  if (selected || reasons.includes(`accept:${e.id}`)) return { ok: true, selected, why: "ok" };
  return { ok: e.applicable, selected: false, why: e.reason };
}

function ExperienceItem({ e, st }: { e: Experience; st: ExpStatus }) {
  return (
    <li className="rounded border border-slate-200 px-2 py-1.5">
      <div className="flex items-center justify-between gap-2">
        <span className="font-mono text-[11px] font-medium text-slate-800">{e.id}</span>
        <div className="flex items-center gap-1">
          {st.selected && (
            <span className="rounded-sm bg-petrol-900 px-1 py-px text-[9.5px] font-medium text-white">seleccionada</span>
          )}
          <span className="rounded-sm border border-slate-200 px-1 py-px text-[9.5px] text-slate-500">{e.material}</span>
        </div>
      </div>
      <p className="mt-0.5 font-mono text-[10.5px] text-slate-600">{e.decision}</p>
      <p className={`mt-0.5 text-[11px] ${st.ok ? "text-slate-500" : "text-amber-800"}`}>
        {REJECT_REASON[st.why] ?? st.why}
      </p>
    </li>
  );
}

type Better = "lower" | "higher";

const METRIC_ROWS: { key: keyof RunMetrics; label: string; better: Better; fmt: (v: number) => string; digits: number }[] = [
  { key: "cost_prospective_usd", label: "Costo prospectivo (post t_diag)", better: "lower", fmt: usd, digits: 0 },
  { key: "stages_done", label: "Etapas completadas", better: "higher", fmt: (v) => num(v), digits: 0 },
  { key: "stages_pending", label: "Etapas pendientes", better: "lower", fmt: (v) => num(v), digits: 0 },
  { key: "set_idle_h", label: "Set ocioso", better: "lower", fmt: (v) => hours(v, 2), digits: 2 },
  { key: "set_interrupt_h", label: "Interrupciones de set", better: "lower", fmt: (v) => hours(v, 2), digits: 2 },
  { key: "deliveries", label: "Entregas", better: "higher", fmt: (v) => num(v), digits: 0 },
  { key: "inadmissible", label: "Planes inadmisibles", better: "lower", fmt: (v) => num(v), digits: 0 },
];

function MetricsTable({
  before,
  after,
  validated,
}: {
  before: RunMetrics;
  after: RunMetrics;
  validated: boolean;
}) {
  return (
    <table className="tnum w-full text-[12px]">
      <thead>
        <tr className="border-b border-slate-200 text-[10.5px] uppercase tracking-wider text-slate-500">
          <th className="py-1 text-left font-medium">Métrica</th>
          <th className="py-1 text-right font-medium">Modelo vigente</th>
          <th className="py-1 text-right font-medium">Con cambio</th>
          <th className="py-1 pl-2 text-right font-medium">Δ</th>
        </tr>
      </thead>
      <tbody>
        {METRIC_ROWS.map((r) => {
          const bRaw = before[r.key];
          const aRaw = after[r.key];
          const b = Number(
            bRaw ?? (r.key === "cost_prospective_usd" ? before.cost_with_pending_usd : bRaw),
          );
          const a = Number(
            aRaw ?? (r.key === "cost_prospective_usd" ? after.cost_with_pending_usd : aRaw),
          );
          const d = a - b;
          const eps = r.digits === 0 ? 0.5 : 1e-6;
          const improved = r.better === "lower" ? d < -eps : d > eps;
          const worse = r.better === "lower" ? d > eps : d < -eps;
          const isError = r.key === "inadmissible" && a > 0;
          const cls = isError
            ? "text-red-700"
            : improved && validated
              ? "text-emerald-700 font-medium"
              : worse
                ? "text-amber-700"
                : "text-slate-400";
          return (
            <tr key={r.key} className="border-b border-slate-100 last:border-b-0">
              <td className="py-1 text-slate-600">{r.label}</td>
              <td className="py-1 text-right text-slate-800">{r.fmt(b)}</td>
              <td className={`py-1 text-right ${isError ? "text-red-700" : "text-slate-800"}`}>{r.fmt(a)}</td>
              <td className={`py-1 pl-2 text-right ${cls}`}>{Math.abs(d) <= eps ? "—" : signed(d, r.digits)}</td>
            </tr>
          );
        })}
        <tr>
          <td className="py-1 text-slate-600">Optimizador (estado · óptimas/llamadas)</td>
          <td className="py-1 text-right font-mono text-[11px] text-slate-800">
            {before.last_solver_status} · {before.solver_optimal}/{before.solver_calls}
          </td>
          <td
            className={`py-1 text-right font-mono text-[11px] ${
              after.last_solver_status === "OPTIMAL" ? "text-slate-800" : "text-red-700"
            }`}
          >
            {after.last_solver_status} · {after.solver_optimal}/{after.solver_calls}
          </td>
          <td className="py-1 pl-2 text-right text-slate-400">{after.solver_fallback > 0 ? `${after.solver_fallback} sin óptimo` : "—"}</td>
        </tr>
      </tbody>
    </table>
  );
}

export default function OpportunityPanel({
  detail,
  evalPre,
  experiences,
  evalRun,
  decisions,
  decisionLoading,
  decisionError,
  onDecide,
}: {
  detail: ScenarioDetail;
  evalPre: EvaluationPrecomputed | null;
  experiences: Experience[];
  evalRun: EvaluationRun | null;
  decisions: DecisionResult[];
  decisionLoading: DecisionAction | null;
  decisionError: string | null;
  onDecide: (action: DecisionAction, note: string) => void;
}) {
  const o = detail.opportunity;
  const isCandidate = o.classification === "candidate";
  const oc = OPP_CLASS[o.classification] ?? { label: o.classification, tone: "neutral" as const };

  const [note, setNote] = useState("");
  const [predict, setPredict] = useState<{
    top_risk?: { signal?: string; severity?: string; recommended_human_prompt?: string; classification?: string } | null;
    n_risks?: number;
  } | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .predict(detail.demo_id)
      .then((p) => alive && setPredict(p))
      .catch(() => alive && setPredict(null));
    return () => {
      alive = false;
    };
  }, [detail.demo_id]);

  const exps = experiences.length ? experiences : detail.experiences;
  const withStatus = exps.map((e) => ({ e, st: experienceStatus(e, o.reasons ?? []) }));
  const applicable = withStatus.filter((x) => x.st.ok);
  const rejected = withStatus.filter((x) => !x.st.ok);
  const metricReasons = (o.reasons ?? []).filter((r) => r.includes("="));

  const source = evalRun ?? evalPre;
  const before = source?.before ?? detail.before;
  const after = source?.after ?? detail.after;
  const econ = source?.economics ?? detail.economics;
  const validated = econ.classification === "VALIDATED_EXPERIMENTAL" && isCandidate;
  const last = decisions[decisions.length - 1];

  return (
    <Panel className="min-w-0">
      <PanelHeader
        title="Oportunidad de mejora del modelo"
        sub={`${o.problem} · parámetro ${o.parameter}`}
        right={
          <span
            className={`inline-flex items-center gap-1.5 rounded-sm border px-2 py-0.5 text-[11px] ${
              oc.tone === "warn" ? "border-amber-300 bg-amber-50 text-amber-800" : "border-slate-300 bg-white text-slate-600"
            }`}
          >
            <Dot tone={oc.tone} />
            {oc.label}
          </span>
        }
      />
      <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
        <div className="grid grid-cols-4 gap-px border-b border-slate-100 bg-slate-100">
          {[
            ["Desviación", pct(o.deviation, 1)],
            ["Incertidumbre", o.uncertainty],
            ["Puntaje oportunidad", num(o.score_opportunity, 2)],
            ["Confianza", num(o.score_confidence, 2)],
          ].map(([k, v]) => (
            <div key={k} className="bg-white px-3 py-1.5">
              <div className="text-[10.5px] uppercase tracking-wider text-slate-500">{k}</div>
              <div
                className={`tnum text-[13px] font-medium ${
                  k === "Incertidumbre" && v !== "baja" ? "text-amber-700" : "text-slate-800"
                }`}
              >
                {v}
              </div>
            </div>
          ))}
        </div>

        {predict?.top_risk && (
          <div className="border-b border-amber-100 bg-amber-50/60 px-3 py-2 text-[12px] text-amber-950">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-semibold tracking-wide text-amber-900">FlowIQ Predict</span>
              <span className="rounded border border-amber-300 bg-white px-1.5 py-0.5 font-mono text-[10px] uppercase">
                {predict.top_risk.severity || "risk"}
              </span>
              <span className="text-[10.5px] text-amber-800">hipótesis predictiva · no hecho validado</span>
            </div>
            <p className="mt-1 leading-snug">{predict.top_risk.signal}</p>
            {predict.top_risk.recommended_human_prompt ? (
              <p className="mt-1 text-[11px] text-amber-900/80">
                Sugerencia: {predict.top_risk.recommended_human_prompt}
              </p>
            ) : null}
          </div>
        )}

        <Block
          title="01 · Problema identificado"
          right={
            <div className="flex items-center gap-1.5">
              <span className="text-[10.5px] text-slate-400">evidencia SIMULATED</span>
              <ClassBadge value="SIMULATED" />
            </div>
          }
        >
          <StepLabel n="01" title="Desviación operativa" />
          <p className="mb-2 text-[12px] leading-snug text-slate-700">
            {o.problem || "Descoordinación entre llegadas y capacidad de descarga / supuesto de unload."}
          </p>
          <UnloadChart events={detail.unload_events_sample} />
        </Block>

        <div className="grid grid-cols-2 border-b border-slate-100">
          <Block title="Hipótesis" className="border-r border-b-0 border-slate-100">
            <ul className="space-y-1">
              {o.hypotheses.map((h) => (
                <li key={h} className="text-[12px] text-slate-700">
                  <span className="font-mono text-[10.5px] text-slate-400">{h}</span>
                  <br />
                  {HYPOTHESIS[h] ?? h}
                </li>
              ))}
            </ul>
            {metricReasons.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1">
                {metricReasons.map((r) => (
                  <span key={r} title={r} className="tnum rounded-sm bg-slate-100 px-1.5 py-0.5 text-[10.5px] text-slate-600">
                    {reasonLabel(r)}
                  </span>
                ))}
              </div>
            )}
          </Block>
          <Block title="Estado" className="border-b-0">
            <KV k="Validación" v={VALIDATION_STATE[o.validation_state] ?? o.validation_state} />
            <KV k="Aplicabilidad" v={<span className="font-mono">{o.applicability}</span>} />
            <KV k="Impacto estimado" v={<span>{usd(o.impact_estimate_usd)}</span>} />
            <KV k="Costo de implementar" v={usd(o.implement_cost_usd)} />
            <KV k="Información faltante" v={o.missing_info.length ? o.missing_info.join(", ") : "ninguna declarada"} />
          </Block>
        </div>

        <Block
          title="Experiencias previas"
          right={<ClassBadge value="SIMULATED" />}
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="mb-1 flex items-center gap-1.5 text-[11px] font-medium text-slate-700">
                <Dot tone="info" /> Aplicables <span className="tnum text-slate-400">({applicable.length})</span>
              </div>
              <ul className="space-y-1">
                {applicable.map(({ e, st }) => (
                  <ExperienceItem key={e.id} e={e} st={st} />
                ))}
                {!applicable.length && <li className="text-[11.5px] text-slate-500">Ninguna aplicable en este contexto.</li>}
              </ul>
            </div>
            <div>
              <div className="mb-1 flex items-center gap-1.5 text-[11px] font-medium text-slate-700">
                <Dot tone="warn" /> Incompatibles / rechazadas <span className="tnum text-slate-400">({rejected.length})</span>
              </div>
              <ul className="space-y-1">
                {rejected.map(({ e, st }) => (
                  <ExperienceItem key={e.id} e={e} st={st} />
                ))}
              </ul>
            </div>
          </div>
        </Block>

        <p className="rounded border border-petrol-100 bg-petrol-50/50 px-3 py-2 text-[12px] text-slate-600">
          Para proponer e interpretar una estrategia usá el <span className="font-medium text-petrol-900">Paso 3</span>{" "}
          (criterio humano). Acá solo se ve el diagnóstico y la comparación precomputada del escenario.
        </p>

        <Block
          title="02 · Comparación objetiva"
          right={
            <div className="flex items-center gap-1.5">
              <span className="font-mono text-[10.5px] text-slate-400">
                {evalRun ? `corrida ${evalRun.run_id.slice(0, 8)}` : (evalPre?.source ?? "precomputado")}
              </span>
              <ClassBadge value={econ.classification} />
            </div>
          }
        >
          <MetricsTable before={before} after={after} validated={validated} />
          <div className="mt-2 grid grid-cols-3 gap-2">
            <div className="rounded border border-slate-200 px-2 py-1.5">
              <div className="flex items-center justify-between">
                <span className="text-[10.5px] uppercase tracking-wider text-slate-500">Ahorro bruto</span>
                <ClassBadge value="ASSUMPTION" />
              </div>
              <div className="tnum text-[13px] font-medium text-slate-800">{usd(econ.gross_saving)}</div>
            </div>
            <div className="rounded border border-slate-200 px-2 py-1.5">
              <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Costo de implementar</div>
              <div className="tnum text-[13px] font-medium text-slate-800">{usd(econ.implement_cost)}</div>
            </div>
            <div
              className={`rounded border px-2 py-1.5 ${
                validated && econ.net_benefit > 0 ? "border-emerald-300 bg-emerald-50/60" : "border-slate-200"
              }`}
            >
              <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Beneficio neto</div>
              <div
                className={`tnum text-[13px] font-semibold ${
                  validated && econ.net_benefit > 0 ? "text-emerald-700" : "text-slate-800"
                }`}
              >
                {usd(econ.net_benefit)}
              </div>
            </div>
          </div>
          {evalPre && (
            <p className="tnum mt-1.5 text-[11px] text-slate-500">
              Puntaje operativo {num(evalPre.score_before.score, 2)} → {num(evalPre.score_after.score, 2)}{" "}
              <span className="font-mono text-[10px] text-slate-400">({evalPre.score_before.formula})</span>
            </p>
          )}
          <p className="mt-0.5 text-[11px] text-slate-500">
            Mismo optimizador ({detail.solver.name}); replay <b className="font-medium">prospectivo</b> desde t_diag.
            Tarifas ASSUMPTION. Neto ≤ 0 ⇒ no hay mejora justificable aunque haya candidato.
          </p>
        </Block>

        <Block title="Decisión humana">
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            rows={2}
            placeholder="Nota para el registro (opcional)"
            className="w-full resize-none rounded border border-slate-300 px-2 py-1.5 text-[12px] focus:border-petrol-700 focus:outline-none"
          />
          <div className="mt-1.5 flex flex-wrap gap-1.5">
            {DECISIONS.map((d) => {
              const gated = d.action === "approve_experimental" && (!isCandidate || !evalRun);
              return (
                <Button
                  key={d.action}
                  variant={d.action === "approve_experimental" ? "primary" : "secondary"}
                  disabled={!!decisionLoading || gated}
                  onClick={() => onDecide(d.action, note)}
                  title={
                    gated
                      ? !isCandidate
                        ? "No hay oportunidad candidata para aprobar"
                        : "Primero ejecutá «Evaluar mejora»"
                      : d.hint
                  }
                >
                  {decisionLoading === d.action && <Spinner />}
                  {d.label}
                </Button>
              );
            })}
          </div>
          {isCandidate && !evalRun && (
            <p className="mt-1 text-[11px] text-slate-500">Aprobar experimental se habilita después de evaluar la mejora.</p>
          )}
          {decisionError && (
            <div className="mt-2">
              <ErrorNote message={`No se registró la decisión: ${decisionError}`} />
            </div>
          )}
          {last && (
            <div className="mt-2 rounded border border-slate-200 bg-slate-50 px-2 py-1.5 text-[12px]">
              <div className="flex items-center justify-between">
                <span className="font-medium text-slate-800">{DECISION_LABEL[last.action] ?? last.action}</span>
                <span className="font-mono text-[10.5px] text-slate-400">{last.decision_id.slice(0, 8)}</span>
              </div>
              <p className="text-slate-600">{last.message}</p>
              <p className="text-[11px] text-slate-500">
                Efecto industrial: <span className="font-mono">{last.industrial_effect}</span>
              </p>
            </div>
          )}
        </Block>
      </div>
    </Panel>
  );
}
