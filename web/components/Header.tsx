"use client";

import type { Health, ScenarioMeta } from "@/lib/types";
import { SCENARIO_ORDER, SCENARIO_SHORT } from "@/lib/labels";
import { Button, Dot } from "./ui";

export default function Header({
  health,
  healthError,
  scenarios,
  scenarioId,
  onScenario,
  onReset,
  busy,
}: {
  health: Health | null;
  healthError: string | null;
  scenarios: ScenarioMeta[];
  scenarioId: string;
  onScenario: (id: string) => void;
  onReset: () => void;
  busy: boolean;
}) {
  const ids = scenarios.length ? scenarios.map((s) => s.id) : [...SCENARIO_ORDER];
  const engineOk = !!health && health.status === "ok" && health.bundle;

  return (
    <header className="flex h-12 shrink-0 items-center gap-4 bg-petrol-900 px-4 text-white">
      <div className="flex items-center gap-3">
        <div className="flex items-baseline gap-1.5">
          <span className="text-[15px] font-semibold tracking-tight">FlowIQ</span>
          <span className="rounded-sm bg-white/10 px-1.5 py-px font-mono text-[11px] text-white/90">L17</span>
        </div>
        <span className="h-5 w-px bg-white/20" aria-hidden />
        <span className="text-[12px] text-white/80">Org Experimental A</span>
        <span
          className="rounded-sm border border-amber-300/70 px-1.5 py-px font-mono text-[10px] font-semibold tracking-wider text-amber-200"
          title="Entorno de laboratorio: datos simulados calibrados con fuentes públicas"
        >
          LAB
        </span>
      </div>

      <nav className="ml-2 flex items-center rounded border border-white/15 bg-petrol-950/40 p-0.5" aria-label="Escenario">
        {ids.map((id) => {
          const active = id === scenarioId;
          const meta = scenarios.find((s) => s.id === id);
          return (
            <button
              key={id}
              type="button"
              onClick={() => onScenario(id)}
              title={meta?.title}
              className={`rounded-[3px] px-2.5 py-1 text-[12px] transition-colors ${
                active ? "bg-white font-medium text-petrol-900" : "text-white/75 hover:bg-white/10 hover:text-white"
              }`}
            >
              {SCENARIO_SHORT[id] ?? id}
            </button>
          );
        })}
      </nav>

      <div className="ml-auto flex items-center gap-4">
        <div className="flex items-center gap-2 text-[12px]" title={healthError ?? undefined}>
          <span className={engineOk ? "" : "animate-pulse"}>
            <Dot tone={healthError ? "error" : engineOk ? "info" : "warn"} />
          </span>
          {healthError ? (
            <span className="text-red-200">Motor no disponible</span>
          ) : health ? (
            <span className="text-white/85">
              Motor <span className="font-mono">{health.engine}</span> · {health.optimizer} ·{" "}
              {health.llm_required ? "requiere LLM" : "sin LLM"}
              {!health.bundle && <span className="text-amber-200"> · bundle ausente</span>}
            </span>
          ) : (
            <span className="text-white/60">Conectando…</span>
          )}
        </div>
        <Button
          variant="ghost"
          onClick={onReset}
          disabled={busy}
          className="!border-white/25 !text-white hover:!bg-white/10"
          title="Vuelve a cargar los datos y borra decisiones, chat y evaluaciones locales"
        >
          Reiniciar demo
        </Button>
      </div>
    </header>
  );
}
