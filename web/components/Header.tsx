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
  juryMode,
  onJuryMode,
}: {
  health: Health | null;
  healthError: string | null;
  scenarios: ScenarioMeta[];
  scenarioId: string;
  onScenario: (id: string) => void;
  onReset: () => void;
  busy: boolean;
  juryMode: boolean;
  onJuryMode: (v: boolean) => void;
}) {
  const ids = scenarios.length ? scenarios.map((s) => s.id) : [...SCENARIO_ORDER];
  const engineOk = !!health && health.status === "ok" && health.bundle;
  const llmMode = health?.llm_provider?.mode;

  return (
    <header className="flex shrink-0 flex-col gap-2 border-b border-slate-200/80 bg-petrol-950 px-4 py-3 text-white shadow-sm">
      <div className="flex flex-wrap items-center gap-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
            <span className="font-[family-name:var(--font-display)] text-[18px] font-semibold tracking-tight">
              FlowIQ
            </span>
            <span className="text-[12px] font-medium text-white/70">Collective Engineering Intelligence</span>
          </div>
          <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-white/55">
            <span>Vaca Muerta · L13</span>
            <span className="text-white/25">·</span>
            <span>Org Experimental A</span>
            <span className="rounded border border-amber-300/50 px-1.5 py-px font-medium tracking-wide text-amber-200">
              LAB
            </span>
            <span className="rounded border border-white/20 px-1.5 py-px text-white/75">GO CONDICIONAL</span>
          </div>
        </div>

        <nav
          className="ml-auto flex items-center rounded-md border border-white/15 bg-black/20 p-0.5"
          aria-label="Escenario de demostración"
        >
          {ids.map((id) => {
            const active = id === scenarioId;
            const meta = scenarios.find((s) => s.id === id);
            return (
              <button
                key={id}
                type="button"
                onClick={() => onScenario(id)}
                title={meta?.title}
                className={`rounded px-3 py-1.5 text-[12px] transition-colors ${
                  active ? "bg-white font-semibold text-petrol-900" : "text-white/75 hover:bg-white/10 hover:text-white"
                }`}
              >
                {SCENARIO_SHORT[id] ?? id}
              </button>
            );
          })}
        </nav>
      </div>

      <div className="flex flex-wrap items-center gap-3 text-[12px]">
        <div className="flex items-center gap-2" title={healthError ?? undefined}>
          <Dot tone={healthError ? "error" : engineOk ? "info" : "warn"} />
          {healthError ? (
            <span className="text-red-200">Motor no disponible</span>
          ) : health ? (
            <span className="text-white/80">
              Motor <span className="font-medium text-white">{health.engine}</span>
              <span className="text-white/40"> · </span>
              {health.optimizer}
              <span className="text-white/40"> · </span>
              {llmMode === "llm_available"
                ? "LLM listo"
                : health?.llm_required
                  ? "LLM requerido (sin key → ERROR)"
                  : "LLM no listo"}
            </span>
          ) : (
            <span className="text-white/55">Conectando…</span>
          )}
        </div>
        <div className="ml-auto flex items-center gap-2">
          <label className="flex cursor-pointer items-center gap-1.5 rounded border border-white/15 px-2 py-1 text-[11px] text-white/80 hover:bg-white/5">
            <input
              type="checkbox"
              checked={juryMode}
              onChange={(e) => onJuryMode(e.target.checked)}
              className="accent-emerald-400"
            />
            Modo jurado
          </label>
          <Button variant="ghost" onClick={onReset} disabled={busy} className="!border-white/20 !text-white hover:!bg-white/10">
            Reiniciar
          </Button>
        </div>
      </div>
    </header>
  );
}
