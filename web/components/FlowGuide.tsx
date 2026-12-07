"use client";

export default function FlowGuide() {
  return (
    <section
      className="rounded-lg border border-petrol-200/80 bg-gradient-to-br from-white via-petrol-50/40 to-slate-50 px-4 py-3"
      data-testid="flow-guide"
    >
      <h2 className="font-[family-name:var(--font-display)] text-[16px] font-semibold tracking-tight text-petrol-950">
        Un caso, un lugar, un resultado
      </h2>
      <p className="mt-1 text-[13px] leading-relaxed text-slate-600">
        1) Elegí escenario arriba (A/B/C). 2) En el panel de abajo elegí perfil de ingeniero y horas de descarga día/noche.
        3) Tocá <span className="font-semibold text-petrol-900">Evaluar caso</span>. Los datos del lab ya vienen
        cargados — no hay upload.
      </p>
    </section>
  );
}
