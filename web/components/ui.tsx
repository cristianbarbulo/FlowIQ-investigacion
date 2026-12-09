"use client";

import { useState, type ReactNode } from "react";

const CLASS_STYLES: Record<string, { label: string; cls: string; title: string }> = {
  REAL_PUBLIC: {
    label: "REAL_PUBLIC",
    cls: "bg-petrol-900 text-white border-petrol-900",
    title: "Dato público real verificado (hash)",
  },
  SIMULATED: {
    label: "SIMULATED",
    cls: "bg-white text-slate-600 border-slate-400 border-dashed",
    title: "Generado por el simulador de laboratorio",
  },
  ASSUMPTION: {
    label: "ASSUMPTION",
    cls: "bg-amber-50 text-amber-800 border-amber-400",
    title: "Supuesto hipotético (p. ej. tarifas de costos)",
  },
  DERIVED: {
    label: "DERIVED",
    cls: "bg-petrol-100 text-petrol-900 border-petrol-700/40",
    title: "Derivado por código de una fuente REAL_PUBLIC",
  },
  VALIDATED_EXPERIMENTAL: {
    label: "VALIDATED_EXPERIMENTAL",
    cls: "bg-slate-100 text-slate-700 border-slate-300",
    title: "Validado en laboratorio con el mismo optimizador; no es validación industrial",
  },
};

export function ClassBadge({ value, className = "" }: { value: string; className?: string }) {
  const key = Object.keys(CLASS_STYLES).find((k) => value?.toUpperCase().startsWith(k)) ?? "";
  const s = CLASS_STYLES[key];
  return (
    <span
      title={s?.title ?? value}
      className={`inline-flex shrink-0 items-center rounded-sm border px-1.5 py-px font-mono text-[9.5px] font-medium leading-4 tracking-wide ${
        s?.cls ?? "border-slate-300 bg-white text-slate-600"
      } ${className}`}
    >
      {s?.label ?? value}
    </span>
  );
}

export function ClassLegend() {
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {["REAL_PUBLIC", "DERIVED", "SIMULATED", "ASSUMPTION"].map((k) => (
        <ClassBadge key={k} value={k} />
      ))}
    </div>
  );
}

export function Panel({
  children,
  className = "",
  ...rest
}: { children: ReactNode; className?: string } & React.HTMLAttributes<HTMLElement>) {
  return (
    <section
      className={`flex min-h-0 flex-col overflow-hidden rounded-md border border-slate-200 bg-white shadow-[0_1px_0_rgba(15,23,42,0.03)] ${className}`}
      {...rest}
    >
      {children}
    </section>
  );
}

export function PanelHeader({ title, right, sub }: { title: string; right?: ReactNode; sub?: string }) {
  return (
    <header className="flex items-center justify-between gap-2 border-b border-slate-200 bg-slate-50/70 px-3 py-2">
      <div className="min-w-0">
        <h2 className="truncate text-[11px] font-semibold uppercase tracking-[0.08em] text-petrol-900">{title}</h2>
        {sub && <p className="truncate text-[11px] text-slate-500">{sub}</p>}
      </div>
      {right}
    </header>
  );
}

export function Block({
  title,
  right,
  children,
  className = "",
}: {
  title: string;
  right?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={`border-b border-slate-100 px-3 py-2.5 last:border-b-0 ${className}`}>
      <div className="mb-1.5 flex items-center justify-between gap-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{title}</h3>
        {right}
      </div>
      {children}
    </div>
  );
}

export function Collapsible({
  title,
  right,
  children,
  defaultOpen = false,
}: {
  title: ReactNode;
  right?: ReactNode;
  children: ReactNode;
  defaultOpen?: boolean;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="rounded border border-slate-200">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="flex w-full items-center justify-between gap-2 px-2 py-1.5 text-left text-[12px] text-slate-700 hover:bg-slate-50"
        aria-expanded={open}
      >
        <span className="flex min-w-0 items-center gap-1.5">
          <Chevron open={open} />
          <span className="truncate">{title}</span>
        </span>
        {right}
      </button>
      {open && <div className="border-t border-slate-200">{children}</div>}
    </div>
  );
}

export function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      width="10"
      height="10"
      viewBox="0 0 10 10"
      className={`shrink-0 text-slate-400 transition-transform ${open ? "rotate-90" : ""}`}
      aria-hidden
    >
      <path d="M3 1.5 6.5 5 3 8.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  );
}

type Tone = "ok" | "warn" | "error" | "neutral" | "info";

const DOT: Record<Tone, string> = {
  ok: "bg-emerald-600",
  warn: "bg-amber-500",
  error: "bg-red-600",
  neutral: "bg-slate-400",
  info: "bg-petrol-700",
};

export function Dot({ tone }: { tone: Tone }) {
  return <span className={`inline-block h-1.5 w-1.5 shrink-0 rounded-full ${DOT[tone]}`} aria-hidden />;
}

export function Button({
  children,
  onClick,
  disabled,
  variant = "secondary",
  className = "",
  title,
  type = "button",
}: {
  children: ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  variant?: "primary" | "secondary" | "ghost" | "danger";
  className?: string;
  title?: string;
  type?: "button" | "submit";
}) {
  const v = {
    primary: "bg-petrol-900 text-white border-petrol-900 hover:bg-petrol-800",
    secondary: "bg-white text-slate-700 border-slate-300 hover:border-petrol-700 hover:text-petrol-900",
    ghost: "bg-transparent text-slate-600 border-transparent hover:bg-slate-100",
    danger: "bg-white text-red-700 border-red-300 hover:bg-red-50",
  }[variant];
  return (
    <button
      type={type}
      title={title}
      onClick={onClick}
      disabled={disabled}
      className={`inline-flex items-center justify-center gap-1.5 rounded border px-2.5 py-1.5 text-[12px] font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-45 ${v} ${className}`}
    >
      {children}
    </button>
  );
}

export function ErrorNote({ message }: { message: string }) {
  return (
    <div className="rounded border border-red-200 bg-red-50 px-2 py-1.5 text-[12px] text-red-700" role="alert">
      {message}
    </div>
  );
}

export function KV({ k, v, mono }: { k: string; v: ReactNode; mono?: boolean }) {
  return (
    <div className="flex items-baseline justify-between gap-3 py-0.5 text-[12px]">
      <span className="text-slate-500">{k}</span>
      <span className={`tnum text-right text-slate-800 ${mono ? "font-mono text-[11px]" : ""}`}>{v}</span>
    </div>
  );
}

export function Spinner() {
  return (
    <span
      className="inline-block h-3 w-3 animate-spin rounded-full border-[1.5px] border-current border-r-transparent"
      aria-hidden
    />
  );
}
