"use client";

import { useEffect, useState } from "react";
import { api, API_URL } from "@/lib/api";
import type { Health } from "@/lib/types";
import LogiRiseFlow from "./LogiRiseFlow";
import { Dot, ErrorNote } from "./ui";

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));

export default function Dashboard() {
  const [health, setHealth] = useState<Health | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);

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
      <header className="sticky top-0 z-30 border-b border-white/10 bg-slate-950/85 px-4 py-3 text-slate-100 backdrop-blur-md">
        <div className="mx-auto flex max-w-[1080px] flex-wrap items-center gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-baseline gap-x-2.5">
              <span className="font-[family-name:var(--font-display)] text-[17px] font-semibold tracking-tight text-white">
                LogiRise
              </span>
              <span className="hidden text-[12px] font-medium text-emerald-300/80 sm:inline">
                A logistics problem is a growth opportunity
              </span>
            </div>
            <div className="mt-0.5 flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
              <span>Vaca Muerta Build</span>
              <span className="text-slate-700">·</span>
              <span>5 problemas · motor completo</span>
            </div>
          </div>
          <div className="ml-auto flex items-center gap-2 text-[12px]">
            <Dot tone={healthError ? "error" : health?.status === "ok" ? "ok" : "warn"} />
            {healthError ? (
              <span className="text-red-300">API offline</span>
            ) : (
              <span className="max-w-[280px] truncate text-slate-400" title={API_URL}>
                {health?.mode_label || health?.engine || "…"}
              </span>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-[1080px] flex-1 space-y-5 px-3 py-5 pb-20 sm:px-5">
        {healthError ? <ErrorNote message={`API: ${healthError}. Levantá uvicorn en ${API_URL}.`} /> : null}
        <LogiRiseFlow />
      </main>
    </div>
  );
}
