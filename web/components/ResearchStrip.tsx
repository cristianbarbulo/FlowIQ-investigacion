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
      <div className="absolute inset-y-1/2 left-0 right-0 h-px bg-slate-200" />
      <div className="absolute top-0 bottom-0 w-px bg-slate-400" style={{ left: x(0) }} />
      <div
        className="absolute top-1/2 h-[3px] -translate-y-1/2 rounded-full bg-petrol-700/60"
        style={{ left: x(Math.min(a, b)), width: `calc(${x(Math.max(a, b))} - ${x(Math.min(a, b))})` }}
      />
      <div
        className="absolute top-1/2 h-2 w-2 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white bg-petrol-900"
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
          Resultados de investigación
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
                <div className="mb-1 flex items-center gap-2">
                  <h3 className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    Split eval · n = {rows[0]?.n ?? "—"} escenarios por método
                  </h3>
                  <ClassBadge value="SIMULATED" />
                  <ClassBadge value="VALIDATED_EXPERIMENTAL" />
                </div>
                <table className="tnum w-full text-[12px]">
                  <thead>
                    <tr className="border-b border-slate-200 text-[10.5px] uppercase tracking-wider text-slate-500">
                      <th className="py-1 text-left font-medium">Método</th>
                      <th className="py-1 text-right font-medium">Costo mediano</th>
                      <th className="py-1 text-right font-medium">Δ medio vs ref.</th>
                      <th className="py-1 text-right font-medium">IC bootstrap (media)</th>
                      <th className="w-[22%] px-3 py-1 text-center font-medium">IC · 0 = referencia</th>
                      <th className="py-1 text-right font-medium">Falsos pos.</th>
                      <th className="py-1 text-right font-medium">Detección</th>
                      <th className="py-1 text-right font-medium">Inadm.</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((r) => {
                      const isE = r.method === "E_flowiq";
                      const fp = Number(r.false_positive_rate);
                      return (
                        <tr key={r.method} className={`border-b border-slate-100 ${isE ? "bg-petrol-50" : ""}`}>
                          <td className={`py-1 ${isE ? "font-medium text-petrol-900" : "text-slate-700"}`}>
                            {METHOD_LABEL[r.method] ?? r.method}
                          </td>
                          <td className="py-1 text-right text-slate-800">{usd(r.median_cost)}</td>
                          <td className="py-1 text-right text-slate-800">{num(r.mean_delta_vs_ref)}</td>
                          <td className="py-1 text-right text-slate-500">
                            [{num(r.boot_mean_lo)}; {num(r.boot_mean_hi)}]
                          </td>
                          <td className="px-3 py-1">
                            <CiBar row={r} lo={lo} hi={hi} />
                          </td>
                          <td className={`py-1 text-right ${fp > 0 ? "text-amber-700" : "text-slate-800"}`}>{pct(fp, 0)}</td>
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
                  Δ en USD hipotéticos (negativo = más barato que la referencia). Costos con tarifas ASSUMPTION. Valores tal
                  como los devuelve <span className="font-mono">/api/research/results</span>; no se interpolan curvas.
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
