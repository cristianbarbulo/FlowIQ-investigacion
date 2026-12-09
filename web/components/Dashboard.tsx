"use client";

import { useEffect, useState } from "react";
import { api, API_URL } from "@/lib/api";
import type { Health } from "@/lib/types";
import L17Demo from "./L17Demo";
import { Dot, ErrorNote } from "./ui";

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));

export default function Dashboard() {
  const [health, setHealth] = useState<Health | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [labOpen, setLabOpen] = useState(false);

  useEffect(() => {
    let alive = true;
    api
      .health()
      .then((h) => alive && setHealth(h))
      .catch((e) => alive && setHealthError(msg(e)));
    return () => {
      alive = false;
    };
  }, []);

  return (
    <div className="flex min-h-screen max-w-[100vw] flex-col">
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-petrol-950 px-4 py-3 text-white shadow-sm">
        <div className="mx-auto flex max-w-[980px] flex-wrap items-center gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-baseline gap-x-2">
              <span className="font-[family-name:var(--font-display)] text-[18px] font-semibold tracking-tight">
                FlowIQ
              </span>
              <span className="text-[12px] font-medium text-white/70">L17 · cambio de programa</span>
            </div>
            <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-white/55">
              <span>Vaca Muerta Build</span>
              <span className="rounded border border-amber-300/40 px-1.5 py-px text-amber-100">
                Modo demo · Adjunto IV real + logística simulada
              </span>
            </div>
          </div>
          <div className="ml-auto flex items-center gap-2 text-[12px]">
            <Dot tone={healthError ? "error" : health?.status === "ok" ? "info" : "warn"} />
            {healthError ? (
              <span className="text-red-200">API offline</span>
            ) : (
              <span className="text-white/80" title={API_URL}>
                {health?.mode_label || health?.engine || "…"}
              </span>
            )}
            <button
              type="button"
              className="rounded border border-white/20 px-2 py-1 text-[11px] text-white/80 hover:bg-white/10"
              onClick={() => setLabOpen((v) => !v)}
            >
              {labOpen ? "Ocultar lab" : "Lab legacy"}
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-[980px] flex-1 space-y-5 px-3 py-4 pb-16 sm:px-4">
        {healthError ? <ErrorNote message={`API: ${healthError}. Levantá uvicorn en ${API_URL}.`} /> : null}
        <L17Demo />
        {labOpen ? (
          <p className="rounded border border-slate-200 bg-slate-50 px-3 py-2 text-[12px] text-slate-600">
            El laboratorio V3 (perfiles / unload) quedó fuera de la demo de jurado. Rama de investigación:{" "}
            <code>research-l17-acceptance</code>. Esta pantalla es solo L17 A/B.
          </p>
        ) : null}
      </main>
    </div>
  );
}
