"use client";

import { useState } from "react";
import type { ResearchResults, ResearchRow } from "@/lib/types";
import { METHOD_LABEL } from "@/lib/labels";
import { num, pct, usd } from "@/lib/format";
import { Chevron, ClassBadge, ClassLegend, ErrorNote } from "./ui";

function CiBar({ row, lo, hi }: { row: ResearchRow; lo: number; hi: number }) {
  const span = hi - lo || 1;
  const x = (v: number) => `${((v - lo) / span) * 100}%`;
  const a = Number(row.boot_mean_lo);
  const b = Number(row.boot_mean_hi);
  const m = Number(row.mean_delta_vs_ref);
  return (
    <div className="relative h-3 w-full" title={`IC bootstrap media: [${num(a)}; ${num(b)}] USD · media ${num(m)} USD`}>
      <div className="absolute inset-y-1/2 left-0 right-0 h-px bg-sky-200" />
      <div className="absolute top-0 bottom-0 w-px bg-slate-500" style={{ left: x(0) }} />
      <div
        className="absolute top-1/2 h-[3px] -translate-y-1/2 rounded-full bg-sky-600/70"
        style={{ left: x(Math.min(a, b)), width: `calc(${x(Math.max(a, b))} - ${x(Math.min(a, b))})` }}
      />
      <div
        className="absolute top-1/2 h-2 w-2 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white bg-sky-800"
        style={{ left: x(m) }}
      />
    </div>
  );
}

export default function ResearchStrip({ data, error }: { data: ResearchResults | null; error: string | null }) {
  const [open, setOpen] = useState(false);
  const v = data?.verdict;
  const rows = data?.summary_eval ?? [];
  const values = rows.flatMap((r) => [Number(r.boot_mean_lo), Number(r.boot_mean_hi), Number(r.mean_delta_vs_ref), 0]);
  const lo = values.length ? Math.min(...values) : -1;
  const hi = values.length ? Math.max(...values) : 1;

  return (
    <section className={`flex flex-col rounded-md border border-slate-200 bg-white shadow-[0_1px_0_rgba(15,23,42,0.03)] ${open ? "" : ""}`}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        className="flex h-9 w-full shrink-0 items-center gap-3 px-4 text-left hover:bg-slate-50"
      >
        <Chevron open={open} />
        <span className="shrink-0 whitespace-nowrap text-[11px] font-semibold uppercase tracking-[0.08em] text-petrol-900">
          Informe lab V3 (fijo)
        </span>
        {error ? (
          <span className="text-[12px] text-red-700">No disponibles: {error}</span>
        ) : v ? (
          <span className="tnum flex min-w-0 items-center gap-3 truncate text-[12px] text-slate-600">
            <span>{v.protocol}</span>
            <span className="text-slate-300">|</span>
            <span>
              FlowIQ vs ref. ({v.reference_selected_on_dev}): <b className="font-medium text-slate-800">{pct(v.E_pct_vs_ref_eval, 1)}</b>
            </span>
            <span>
              falsos positivos <b className="font-medium text-slate-800">{pct(v.E_false_positive_rate_eval, 0)}</b>
            </span>
            <span>
              detección <b className="font-medium text-slate-800">{pct(v.E_detect_ok_rate_eval, 0)}</b>
            </span>
            <span>
              criterio económico 5%:{" "}
              <b className={`font-medium ${v.criteria_economic_5pct ? "text-emerald-700" : "text-amber-700"}`}>
                {v.criteria_economic_5pct ? "cumplido" : "no cumplido"}
              </b>
            </span>
            <span className="text-slate-400">{num(v.total_solver_calls)} llamadas al solver</span>
          </span>
        ) : (
          <span className="text-[12px] text-slate-400">Cargando…</span>
        )}
        <span className="ml-auto hidden shrink-0 min-[1420px]:block">
          <ClassLegend />
        </span>
      </button>

      {open && (
        <div className="scroll-thin max-h-[70vh] overflow-y-auto border-t border-slate-200 px-4 py-3">
          {error && <ErrorNote message={error} />}
          {data && v && (
            <div className="grid gap-5 lg:grid-cols-[1fr_300px]">
              <div>
                <div className="mb-1 flex flex-wrap items-center gap-2">
                  <h3 className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Split eval · n = {rows[0]?.n ?? "—"} escenarios por método
                  </h3>
                  <ClassBadge value="SIMULATED" />
                  <ClassBadge value="VALIDATED_EXPERIMENTAL" />
                </div>
                <div className="mb-2 rounded-md border border-violet-200 bg-violet-50 px-3 py-2 text-[12px] leading-relaxed text-violet-950">
                  <p className="font-semibold">Esto NO se actualiza al Evaluar caso ni al cambiar el perfil.</p>
                  <p className="mt-0.5 text-[11.5px] text-violet-900/90">
                    Son resultados <b>precomputados</b> del protocolo V3 (N=12 escenarios de lab, métodos A–F). El costo
                    mediano ~1.467.232 es un resumen histórico del experimento, no el costo de tu corrida de arriba.
                    Tu caso vivo está en el bloque <b>Resultados · Continuidad/…</b> (ej. 1.572.716 → 1.492.464).
                  </p>
                  <p className="mt-1 text-[11.5px] text-violet-900/90">
                    Referencia del benchmark: <span className="font-semibold">C (Eventos)</span>. Columnas clave:{" "}
                    <span className="rounded bg-amber-100 px-1 font-medium text-amber-900">Δ vs C</span>,{" "}
                    <span className="rounded bg-sky-100 px-1 font-medium text-sky-900">IC</span>,{" "}
                    <span className="rounded bg-rose-100 px-1 font-medium text-rose-900">Falsos pos.</span>
                  </p>
                </div>
                <table className="tnum w-full text-[12px]">
                  <thead>
                    <tr className="border-b border-slate-200 text-[10.5px] uppercase tracking-wider text-slate-500">
                      <th className="py-1 text-left font-medium">Método</th>
                      <th className="py-1 text-right font-medium">Costo mediano</th>
                      <th className="bg-amber-50 py-1 text-right font-semibold text-amber-900">Δ medio vs C</th>
                      <th className="bg-sky-50 py-1 text-right font-semibold text-sky-900">IC bootstrap</th>
                      <th className="w-[22%] bg-sky-50 px-3 py-1 text-center font-semibold text-sky-900">IC · 0 = C</th>
                      <th className="bg-rose-50 py-1 text-right font-semibold text-rose-900">Falsos pos.</th>
                      <th className="py-1 text-right font-medium">Detección</th>
                      <th className="py-1 text-right font-medium">Inadm.</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((r) => {
                      const isE = r.method === "E_flowiq";
                      const isC = r.method === "C_events";
                      const isF = r.method === "F_oracle";
                      const fp = Number(r.false_positive_rate);
                      const rowBg = isC
                        ? "bg-violet-50/80"
                        : isE
                          ? "bg-petrol-50"
                          : isF
                            ? "bg-slate-50"
                            : "";
                      return (
                        <tr key={r.method} className={`border-b border-slate-100 ${rowBg}`}>
                          <td className={`py-1 ${isE || isC ? "font-medium text-petrol-900" : "text-slate-700"}`}>
                            {METHOD_LABEL[r.method] ?? r.method}
                            {isC && (
                              <span className="ml-1.5 rounded bg-violet-200/80 px-1 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-violet-900">
                                ref.
                              </span>
                            )}
                            {isF && (
                              <span className="ml-1.5 rounded bg-slate-200 px-1 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-slate-600">
                                cota
                              </span>
                            )}
                          </td>
                          <td className="py-1 text-right text-slate-800">{usd(r.median_cost)}</td>
                          <td className="bg-amber-50/60 py-1 text-right font-medium text-amber-950">
                            {isC ? "0 (base)" : num(r.mean_delta_vs_ref)}
                          </td>
                          <td className="bg-sky-50/60 py-1 text-right text-sky-950">
                            {isC ? "—" : `[${num(r.boot_mean_lo)}; ${num(r.boot_mean_hi)}]`}
                          </td>
                          <td className="bg-sky-50/60 px-3 py-1">{isC ? <span className="text-[11px] text-violet-700">línea 0</span> : <CiBar row={r} lo={lo} hi={hi} />}</td>
                          <td
                            className={`bg-rose-50/60 py-1 text-right font-medium ${fp > 0 ? "text-rose-800" : "text-slate-800"}`}
                          >
                            {pct(fp, 0)}
                          </td>
                          <td className="py-1 text-right text-slate-800">{pct(r.detect_ok_rate, 0)}</td>
                          <td className={`py-1 text-right ${Number(r.inadmissible_total) > 0 ? "text-red-700" : "text-slate-800"}`}>
                            {r.inadmissible_total}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
                <p className="mt-1.5 text-[11px] text-slate-500">
                  Δ en USD hipotéticos (negativo = más barato que <b className="text-violet-800">C</b>). Costos ASSUMPTION.
                  Oráculo (F) usa el mecanismo verdadero del lab — no es un producto desplegable.
                </p>
              </div>

              <div className="space-y-3 text-[12px]">
                <div>
                  <h3 className="mb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-500">Clasificación de datos</h3>
                  <ClassLegend />
                </div>
                <div>
                  <h3 className="mb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-500">Veredicto</h3>
                  <ul className="space-y-0.5 text-slate-700">
                    <li className="flex justify-between">
                      <span>Mejora económica ≥ 5%</span>
                      <span className={v.criteria_economic_5pct ? "text-emerald-700" : "text-amber-700"}>
                        {v.criteria_economic_5pct ? "cumplido" : "no cumplido"}
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span>Falsos positivos controlados</span>
                      <span className={v.criteria_fp_controlled ? "text-slate-800" : "text-amber-700"}>
                        {v.criteria_fp_controlled ? "sí" : "no"}
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span>FP FlowIQ vs estructurado</span>
                      <span className="tnum">
                        {pct(v.E_false_positive_rate_eval, 0)} vs {pct(v.D_false_positive_rate_eval, 0)}
                      </span>
                    </li>
                    <li className="flex justify-between gap-2">
                      <span>Productividad humana 30%</span>
                      <span className="text-right text-slate-500">{v.human_productivity_30pct}</span>
                    </li>
                    <li className="flex justify-between">
                      <span>Optimizador</span>
                      <span className="text-right font-mono text-[11px]">{v.optimizer}</span>
                    </li>
                  </ul>
                </div>
                <div>
                  <div className="mb-1 flex items-center gap-2">
                    <h3 className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">Calibración</h3>
                    <ClassBadge value="DERIVED" />
                    <ClassBadge value="REAL_PUBLIC" />
                  </div>
                  <p className="tnum text-slate-700">
                    Arena mediana por etapa: <b className="font-medium">{num(data.calibration.arena_p50_tn_per_stage, 1)} t</b>{" "}
                    (n = {num(data.calibration.n_calibration)})
                  </p>
                  <p className="truncate font-mono text-[10px] text-slate-400" title={data.calibration.sha256}>
                    sha256 {data.calibration.sha256}
                  </p>
                  <ul className="mt-1 list-disc space-y-0.5 pl-4 text-[11px] text-slate-500">
                    {data.calibration.limitation.map((l) => (
                      <li key={l}>{l}</li>
                    ))}
                  </ul>
                </div>
                {data.charts.length > 0 && (
                  <p className="text-[10.5px] text-slate-400">
                    Gráficos del informe en el repositorio: <span className="font-mono">{data.charts.join(", ")}</span>
                  </p>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
