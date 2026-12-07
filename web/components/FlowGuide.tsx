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
        Elegí escenario y perfil: se cargan solos los parámetros de ese criterio y se evalúa con OR-Tools/SimPy.
        Podés retocar los números y volver a Evaluar. No es una red neuronal: son perfiles tipados + optimizador.
      </p>
    </section>
  );
}