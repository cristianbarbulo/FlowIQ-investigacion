"use client";

export default function FlowGuide() {
  return (
    <section
      className="rounded-lg border border-petrol-200/80 bg-gradient-to-br from-white via-petrol-50/40 to-slate-50 px-4 py-3"
      data-testid="flow-guide"
    >
      <h2 className="font-[family-name:var(--font-display)] text-[16px] font-semibold tracking-tight text-petrol-950">
        Un caso — datos directos
      </h2>
      <p className="mt-1 text-[13px] leading-relaxed text-slate-600">
        Elegí escenario (A/B/C), perfil y números: descarga día/noche, posiciones, escalón, stock, congestión,
        ventana de cuadrilla. Un botón Evaluar. Sin chat ni texto libre.
      </p>
    </section>
  );
}