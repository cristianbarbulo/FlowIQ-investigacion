"use client";

import { ClassBadge } from "./ui";

const STEPS = [
  {
    n: "1",
    title: "Datos ya cargados",
    body: "Al abrir la app, la API lee el paquete de laboratorio (bundle). No hay botón de subir Excel: las fuentes aparecen abajo con su etiqueta (real, simulado, supuesto).",
  },
  {
    n: "2",
    title: "Ver la oportunidad",
    body: "Elegí el escenario arriba (A / B / C). Revisá la desviación, el gráfico y si el beneficio prospectivo justifica un cambio.",
  },
  {
    n: "3",
    title: "Proponer criterio",
    body: "En «Inteligencia colectiva» escribí una estrategia en español → Interpretar → Confirmar. Ahí entra el motor OR-Tools (sin inventar números).",
  },
  {
    n: "4",
    title: "Preguntar al asistente",
    body: "Consultá fuentes, economía o experiencias. Si falta API key o hay fallo, verás ERROR (no hay respuesta inventada).",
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
            Cómo usar FlowIQ en 4 pasos
          </h2>
          <p className="mt-1 text-[13px] leading-relaxed text-slate-600">
            Laboratorio L17 · los datos operativos de descarga/stock son <ClassBadge value="SIMULATED" className="align-middle" />{" "}
            · la calibración pública es <ClassBadge value="REAL_PUBLIC" className="align-middle" /> /{" "}
            <ClassBadge value="DERIVED" className="align-middle" /> · los costos son{" "}
            <ClassBadge value="ASSUMPTION" className="align-middle" />.
          </p>
        </div>
        <p className="max-w-xs rounded-md border border-amber-200 bg-amber-50 px-2.5 py-2 text-[11.5px] leading-snug text-amber-950">
          No hace falta «cargar» nada a mano en esta demo. El paquete ya viene armado al arrancar la API.
        </p>
      </div>
      <ol className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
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
    </section>
  );
}
