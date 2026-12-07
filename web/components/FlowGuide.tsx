"use client";

import { ClassBadge } from "./ui";

const STEPS = [
  {
    n: "1",
    title: "Mirar los datos (ya cargados)",
    body: "En esta demo no subís archivos. La API ya leyó el bundle. Abajo ves qué es real, qué es simulado y qué es supuesto.",
  },
  {
    n: "2",
    title: "Elegir escenario y ver el diagnóstico",
    body: "Arriba: A / B / C. Revisá la desviación y si el beneficio prospectivo justifica un cambio.",
  },
  {
    n: "3",
    title: "Escribir tu criterio y evaluar",
    body: "En el Paso 3: escribí la estrategia → Interpretar → Confirmar. El motor OR-Tools calcula el resultado (sin inventar números).",
  },
];

const DATA_ROWS = [
  {
    what: "Adjunto IV + calibración",
    where: "Bundle / datos públicos",
    use: "Calibrar el lab (arenas/etapas)",
    cls: "REAL_PUBLIC",
  },
  {
    what: "Descargas, stock, plan, TMS",
    where: "Simulador del escenario",
    use: "Operación del caso A/B/C",
    cls: "SIMULATED",
  },
  {
    what: "Costos / tarifas",
    where: "Economía de laboratorio",
    use: "Calcular beneficio neto",
    cls: "ASSUMPTION",
  },
  {
    what: "Tu criterio (texto)",
    where: "Paso 3 · caja «Criterio humano»",
    use: "Propuesta a tipar y evaluar",
    cls: "DERIVED",
  },
];

export default function FlowGuide() {
  return (
    <section
      className="rounded-lg border border-petrol-200/80 bg-gradient-to-br from-white via-petrol-50/40 to-slate-50 px-4 py-4 shadow-[0_1px_0_rgba(15,23,42,0.04)]"
      data-testid="flow-guide"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 max-w-2xl">
          <h2 className="font-[family-name:var(--font-display)] text-[17px] font-semibold tracking-tight text-petrol-950">
            Cómo usar FlowIQ en 3 pasos
          </h2>
          <p className="mt-1 text-[13px] leading-relaxed text-slate-600">
            Laboratorio L17 · no hay upload de Excel en pantalla. Los datos del caso ya están en el motor al arrancar.
          </p>
        </div>
        <p className="max-w-xs rounded-md border border-amber-200 bg-amber-50 px-2.5 py-2 text-[11.5px] leading-snug text-amber-950">
          Lo único que «cargás» vos es el criterio humano en el Paso 3 (texto en español). Todo lo demás ya viene del
          paquete.
        </p>
      </div>

      <ol className="mt-4 grid gap-3 sm:grid-cols-3">
        {STEPS.map((s) => (
          <li
            key={s.n}
            className="rounded-md border border-slate-200/90 bg-white/90 px-3 py-2.5 shadow-[0_1px_0_rgba(15,23,42,0.03)]"
          >
            <div className="flex items-baseline gap-2">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-petrol-900 text-[11px] font-semibold text-white">
                {s.n}
              </span>
              <span className="text-[13px] font-semibold text-petrol-950">{s.title}</span>
            </div>
            <p className="mt-1.5 text-[12px] leading-relaxed text-slate-600">{s.body}</p>
          </li>
        ))}
      </ol>

      <div className="mt-4 overflow-x-auto rounded-md border border-slate-200 bg-white">
        <table className="w-full min-w-[640px] text-left text-[12px]" data-testid="data-map">
          <thead className="bg-slate-50 text-[10.5px] uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-3 py-2 font-semibold">Qué dato</th>
              <th className="px-3 py-2 font-semibold">Dónde está</th>
              <th className="px-3 py-2 font-semibold">Para qué se usa</th>
              <th className="px-3 py-2 font-semibold">Tipo</th>
            </tr>
          </thead>
          <tbody>
            {DATA_ROWS.map((r) => (
              <tr key={r.what} className="border-t border-slate-100">
                <td className="px-3 py-2 font-medium text-slate-800">{r.what}</td>
                <td className="px-3 py-2 text-slate-600">{r.where}</td>
                <td className="px-3 py-2 text-slate-600">{r.use}</td>
                <td className="px-3 py-2">
                  <ClassBadge value={r.cls} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
