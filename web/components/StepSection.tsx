"use client";

import type { ReactNode } from "react";

export default function StepSection({
  step,
  title,
  subtitle,
  children,
  id,
}: {
  step: string;
  title: string;
  subtitle?: string;
  children: ReactNode;
  id?: string;
}) {
  return (
    <section id={id} className="scroll-mt-24 space-y-2.5" data-step={step}>
      <header className="flex flex-wrap items-end gap-x-3 gap-y-1 border-b border-slate-200/80 pb-2">
        <span className="rounded bg-petrol-900 px-2 py-0.5 font-mono text-[11px] font-semibold tracking-wide text-white">
          Paso {step}
        </span>
        <h2 className="font-[family-name:var(--font-display)] text-[16px] font-semibold tracking-tight text-petrol-950">
          {title}
        </h2>
        {subtitle ? <p className="w-full text-[12.5px] text-slate-500 sm:w-auto sm:flex-1">{subtitle}</p> : null}
      </header>
      {children}
    </section>
  );
}
