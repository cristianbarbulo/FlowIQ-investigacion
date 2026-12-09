"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";
import L17Demo from "./L17Demo";

type EarlyWarning = {
  active: boolean;
  lead: string;
  lead_hours: number;
  title: string;
  message: string;
  operator_action: string;
  fracture_stop_risk: string;
  signal?: { wind_kmh_max_tomorrow?: number; condition?: string; date?: string };
};

type Dataset = {
  id: string;
  kind: string;
  label: string;
  source: string;
  note?: string;
  classification?: string;
  publisher?: string;
  n_total_rows?: number;
  n_vaca_muerta_nc?: number;
  n_calibration?: number;
  filter?: string;
  download_url?: string;
  sha256?: string;
  file_local?: string;
  period?: { min?: string; max?: string };
  metrics_used_in_engine?: {
    sand_per_stage_t_p50?: number;
    sand_per_stage_t_p10?: number;
    sand_per_stage_t_p90?: number;
    stages_per_well_p50?: number;
    engine_field?: string;
    how?: string;
  };
  fields_in_csv_examples?: string[];
  not_in_dataset?: string[];
};

export default function LogiRiseFlow() {
  const [collaborative, setCollaborative] = useState(false);
  const [warn, setWarn] = useState<EarlyWarning | null>(null);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [loadingMeta, setLoadingMeta] = useState(true);

  const loadMeta = useCallback(async () => {
    setLoadingMeta(true);
    setErr(null);
    try {
      const [wRes, dRes, fRes] = await Promise.all([
        fetch(`${API_URL}/api/logirise/early-warning`, { cache: "no-store" }),
        fetch(`${API_URL}/api/logirise/datasets`, { cache: "no-store" }),
        fetch(`${API_URL}/api/logirise/flow?collaborative=${collaborative}`, { cache: "no-store" }),
      ]);
      if (!wRes.ok || !dRes.ok || !fRes.ok) throw new Error("No se pudo cargar KnowRise meta");
      setWarn((await wRes.json()) as EarlyWarning);
      const dBody = (await dRes.json()) as { datasets: Dataset[] };
      setDatasets(dBody.datasets || []);
      // touch flow so collaborative mode is exercised server-side
      await fRes.json();
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setLoadingMeta(false);
    }
  }, [collaborative]);

  useEffect(() => {
    void loadMeta();
  }, [loadMeta]);

  return (
    <div className="space-y-5" data-testid="logirise-flow">
      {/* Pitch jurado · gestión del conocimiento */}
      <section
        data-testid="knowrise-pitch"
        className="overflow-hidden rounded-2xl border border-emerald-500/25 bg-gradient-to-br from-slate-900 via-slate-950 to-emerald-950/50 shadow-[0_24px_70px_rgba(0,0,0,0.5)]"
      >
        <div className="px-5 py-6 sm:px-7 sm:py-7">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="min-w-0 max-w-3xl">
              <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-emerald-400/90">
                Gestión del conocimiento operativo · Vaca Muerta Build
              </p>
              <h1 className="mt-1.5 font-[family-name:var(--font-display)] text-[30px] font-semibold leading-[1.1] tracking-tight text-white sm:text-[36px]">
                KnowRise
              </h1>
              <p className="mt-2 text-[16px] font-medium text-emerald-200/95">
                From individual experience to collective intelligence
              </p>
              <p className="mt-4 text-[15px] leading-relaxed text-slate-200" data-testid="knowrise-manifesto">
                No queremos que la inteligencia artificial{" "}
                <span className="font-semibold text-white">reemplace</span> la experiencia del operador. Queremos
                que esa experiencia deje de ser individual y se convierta en{" "}
                <span className="font-semibold text-emerald-200">inteligencia colectiva</span>: medible, verificable y
                reutilizable — por el mismo operador y por quienes vengan después, mejorando las curvas de
                aprendizaje.
              </p>
              <p className="mt-3 text-[13px] italic text-slate-400">Una evolución humana de las decisiones operativas.</p>
            </div>
            <label className="flex w-full max-w-[240px] cursor-pointer items-center gap-2.5 rounded-xl border border-slate-600/80 bg-slate-900/90 px-3.5 py-3 text-[12px] text-slate-200 shadow-inner sm:w-auto">
              <input
                data-testid="logirise-collaborative"
                type="checkbox"
                checked={collaborative}
                onChange={(e) => setCollaborative(e.target.checked)}
                className="h-4 w-4 accent-emerald-500"
              />
              <span>
                <span className="block font-semibold text-white">PLUS colaborativo</span>
                <span className="block text-[11px] leading-snug text-slate-400">
                  {collaborative
                    ? "Compartís solo el mejor histórico similar (sin datos privados)"
                    : "Uso interno: conocimiento de tu personal / org"}
                </span>
              </span>
            </label>
          </div>

          <div className="mt-6" data-testid="knowrise-solves">
            <p className="text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-400">Qué resuelve</p>
            <div className="mt-2.5 grid gap-2 sm:grid-cols-2">
              {[
                {
                  t: "Cambio de operador",
                  d: "El próximo turno hereda el criterio y el resultado, no solo un WhatsApp suelto.",
                },
                {
                  t: "Fatiga del operador",
                  d: "Patrones similares y avisos D-1 bajan la dependencia de memoria bajo presión.",
                },
                {
                  t: "Renuncia o jubilación",
                  d: "La curva de aprendizaje queda en el sistema; no se pierde con la persona.",
                },
                {
                  t: "Crecimiento compartido",
                  d: "Un acierto documentado eleva a todos — y, si activás PLUS, entre empresas.",
                },
              ].map((x) => (
                <div
                  key={x.t}
                  className="rounded-xl border border-slate-700/80 bg-slate-950/55 px-3.5 py-3"
                >
                  <div className="text-[13px] font-semibold text-white">{x.t}</div>
                  <p className="mt-1 text-[12px] leading-snug text-slate-400">{x.d}</p>
                </div>
              ))}
            </div>
          </div>

          <p className="mt-5 rounded-xl border border-slate-700/60 bg-slate-950/40 px-3.5 py-2.5 text-[13px] leading-relaxed text-slate-300">
            En la demo: validás un problema logístico → conectás datasets → mirás históricos similares → el motor
            (SimPy + OR-Tools) propone con evidencia.{" "}
            <span className="font-medium text-white">Decide Laura</span>; la IA no despacha sola. Restricción: el
            fracking no se frena.
          </p>

          <ol
            className="mt-4 grid gap-2 sm:grid-cols-4"
            data-testid="logirise-steps-strip"
            aria-label="Cuatro pasos KnowRise"
          >
            {[
              { n: 1, t: "Problema validado", d: "5 casos operativos" },
              { n: 2, t: "Datasets", d: "Clima · Waze · Maps · IV" },
              { n: 3, t: "Histórico similar", d: collaborative ? "Shareable" : "Interno + shareable" },
              { n: 4, t: "Propuesta + motor", d: "A/B · SimPy · CP-SAT" },
            ].map((s) => (
              <li
                key={s.n}
                data-testid={`logirise-step-${s.n}`}
                className="rounded-xl border border-slate-700/70 bg-slate-950/50 px-3 py-2.5"
              >
                <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-400/80">
                  Paso {s.n}
                </div>
                <div className="mt-0.5 text-[13px] font-semibold text-white">{s.t}</div>
                <div className="text-[11px] text-slate-400">{s.d}</div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {err ? <ErrorNote message={err} /> : null}

      {/* D-1 warning */}
      {warn?.active ? (
        <div
          data-testid="logirise-early-warning"
          className="rounded-2xl border border-amber-400/35 bg-amber-500/10 px-5 py-4 text-amber-50"
          role="status"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-amber-400 px-2 py-0.5 text-[11px] font-bold uppercase tracking-wide text-slate-950">
              Aviso {warn.lead}
            </span>
            <span className="rounded-md border border-amber-400/40 px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide text-amber-100">
              SIMULATED
            </span>
            {warn.signal?.wind_kmh_max_tomorrow != null ? (
              <span className="text-[12px] text-amber-100/80">
                Viento mañana ~{Math.round(warn.signal.wind_kmh_max_tomorrow)} km/h · {warn.signal.condition}
              </span>
            ) : null}
          </div>
          <p className="mt-2 text-[15px] font-semibold text-white">{warn.title}</p>
          <p className="mt-1 text-[13px] leading-relaxed text-amber-50/90">{warn.message}</p>
          <p className="mt-2 text-[12px] text-amber-100/75">
            {warn.operator_action} · Riesgo de parar fractura:{" "}
            <span className="font-semibold text-emerald-300">{warn.fracture_stop_risk}</span>
          </p>
        </div>
      ) : loadingMeta ? (
        <div className="flex items-center gap-2 text-[13px] text-slate-400">
          <Spinner /> Cargando aviso D-1…
        </div>
      ) : null}

      {/* Datasets (step 2) — Adjunto IV REAL destacado */}
      <Panel data-testid="logirise-datasets">
        <PanelHeader
          title="2 · Datasets conectados"
          sub="Lo REAL_PUBLIC está arriba · el resto es simulado para la demo"
        />
        {(() => {
          const adj = datasets.find((d) => d.id === "adjunto_iv");
          const others = datasets.filter((d) => d.id !== "adjunto_iv");
          const m = adj?.metrics_used_in_engine;
          return (
            <div className="space-y-0">
              {adj ? (
                <div
                  data-testid="logirise-adjunto-iv"
                  className="border-b border-emerald-500/30 bg-gradient-to-br from-emerald-950/50 via-slate-900 to-slate-950 px-4 py-4 sm:px-5"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-md bg-emerald-400 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-slate-950">
                          REAL_PUBLIC
                        </span>
                        <span className="rounded-md border border-emerald-400/40 px-1.5 py-0.5 font-mono text-[10px] text-emerald-200">
                          → DERIVED en motor
                        </span>
                      </div>
                      <h3 className="mt-2 text-[16px] font-semibold text-white">{adj.label}</h3>
                      <p className="mt-1 text-[12.5px] text-slate-300">
                        {adj.publisher || "datos.energia.gob.ar"} · archivo local{" "}
                        <code className="text-emerald-200/90">{adj.file_local || "data/raw/adjunto_iv.csv"}</code>
                      </p>
                    </div>
                    {adj.download_url ? (
                      <a
                        href={adj.download_url}
                        target="_blank"
                        rel="noreferrer"
                        className="rounded-lg border border-emerald-400/40 bg-emerald-500/10 px-3 py-1.5 text-[11px] font-medium text-emerald-100 hover:bg-emerald-500/20"
                      >
                        Ver fuente pública ↗
                      </a>
                    ) : null}
                  </div>

                  <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
                    <div className="rounded-xl border border-emerald-500/25 bg-slate-950/60 px-3 py-2.5">
                      <div className="text-[10px] uppercase tracking-wider text-emerald-300/80">En el motor</div>
                      <div className="tnum mt-0.5 text-[22px] font-semibold text-white">
                        ~{m?.sand_per_stage_t_p50 != null ? Math.round(m.sand_per_stage_t_p50) : "—"} t
                      </div>
                      <div className="text-[11px] text-slate-400">arena / etapa · p50 VM</div>
                    </div>
                    <div className="rounded-xl border border-slate-700 bg-slate-950/60 px-3 py-2.5">
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">Pozos calibrados</div>
                      <div className="tnum mt-0.5 text-[22px] font-semibold text-white">
                        {adj.n_calibration?.toLocaleString("es-AR") ?? "—"}
                      </div>
                      <div className="text-[11px] text-slate-400">
                        de {adj.n_total_rows?.toLocaleString("es-AR") ?? "—"} filas ·{" "}
                        {adj.n_vaca_muerta_nc?.toLocaleString("es-AR") ?? "—"} VM NC
                      </div>
                    </div>
                    <div className="rounded-xl border border-slate-700 bg-slate-950/60 px-3 py-2.5">
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">p10 · p90 arena/etapa</div>
                      <div className="tnum mt-0.5 text-[18px] font-semibold text-white">
                        {m?.sand_per_stage_t_p10 != null ? Math.round(m.sand_per_stage_t_p10) : "—"} –{" "}
                        {m?.sand_per_stage_t_p90 != null ? Math.round(m.sand_per_stage_t_p90) : "—"} t
                      </div>
                      <div className="text-[11px] text-slate-400">
                        etapas/pozo p50: {m?.stages_per_well_p50 ?? "—"}
                      </div>
                    </div>
                    <div className="rounded-xl border border-slate-700 bg-slate-950/60 px-3 py-2.5">
                      <div className="text-[10px] uppercase tracking-wider text-slate-500">Período en CSV</div>
                      <div className="mt-0.5 text-[12px] font-medium leading-snug text-slate-100">
                        {(adj.period?.min || "").slice(0, 10) || "—"} → {(adj.period?.max || "").slice(0, 10) || "—"}
                      </div>
                      <div className="mt-1 truncate font-mono text-[9px] text-slate-500" title={adj.sha256}>
                        sha256 {(adj.sha256 || "").slice(0, 16)}…
                      </div>
                    </div>
                  </div>

                  <p className="mt-3 text-[12px] leading-relaxed text-slate-300">
                    <span className="font-semibold text-emerald-200">Qué usa el motor:</span>{" "}
                    {m?.how || adj.note} Campo:{" "}
                    <code className="text-emerald-100">{m?.engine_field || "sand_per_stage_t"}</code>.
                  </p>
                  {adj.filter ? (
                    <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
                      <span className="font-medium text-slate-300">Filtro calibración:</span> {adj.filter}
                    </p>
                  ) : null}

                  <div className="mt-3 grid gap-3 sm:grid-cols-2">
                    <div>
                      <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        Campos reales del CSV (ejemplos)
                      </div>
                      <div className="mt-1.5 flex flex-wrap gap-1">
                        {(adj.fields_in_csv_examples || []).map((f) => (
                          <span
                            key={f}
                            className="rounded border border-slate-600 bg-slate-950/70 px-1.5 py-0.5 font-mono text-[10px] text-slate-300"
                          >
                            {f}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div>
                      <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        No viene en Adjunto IV (no inventamos)
                      </div>
                      <ul className="mt-1.5 list-disc space-y-0.5 pl-4 text-[11px] text-slate-400">
                        {(adj.not_in_dataset || []).map((x) => (
                          <li key={x}>{x}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              ) : null}

              <div className="grid gap-px bg-slate-800 sm:grid-cols-2 lg:grid-cols-4">
                {others.map((d) => (
                  <div key={d.id} className="bg-slate-900 px-4 py-3">
                    <div className="flex items-start justify-between gap-2">
                      <div className="text-[13px] font-medium text-slate-100">{d.label}</div>
                      <span
                        className={`shrink-0 rounded border px-1.5 py-0.5 font-mono text-[9.5px] uppercase tracking-wide ${
                          d.source === "SIMULATED"
                            ? "border-amber-500/40 text-amber-200"
                            : "border-slate-600 text-slate-300"
                        }`}
                      >
                        {d.source}
                      </span>
                    </div>
                    <p className="mt-1 text-[11px] leading-snug text-slate-400">{d.note}</p>
                  </div>
                ))}
              </div>
            </div>
          );
        })()}
      </Panel>

      {/* KPI strip knowledge */}
      <div className="grid gap-3 sm:grid-cols-3" data-testid="logirise-kpi">
        <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-300/80">
            Norte knowledge
          </div>
          <div className="mt-1 text-[15px] font-semibold text-white">Menos sobrecompra de arena</div>
          <div className="text-[11px] text-emerald-100/70">sin secar el buffer del set</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Restricción dura</div>
          <div className="mt-1 text-[15px] font-semibold text-white">Fractura jamás se para</div>
          <div className="text-[11px] text-slate-400">riesgo demo = 0</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Modo</div>
          <div className="mt-1 text-[15px] font-semibold text-white" data-testid="logirise-history-mode">
            {collaborative ? "Modo colaborativo" : "Modo interno"}
          </div>
          <div className="text-[11px] text-slate-400">
            {collaborative ? "solo shareable entre empresas" : "histórico completo de tu personal"}
          </div>
        </div>
      </div>

      {/* MAIN: 5 problems + full engine */}
      <section className="space-y-3" data-testid="logirise-engine-block">
        <div className="flex flex-wrap items-end justify-between gap-2 px-0.5">
          <div>
            <h2 className="font-[family-name:var(--font-display)] text-[18px] font-semibold text-white">
              1 · Problemas validados · elegí y corré el sistema completo
            </h2>
            <p className="mt-0.5 text-[13px] text-slate-400">
              Cada botón es un caso distinto. Resultados A/B + SimPy + OR-Tools según ese problema.
            </p>
          </div>
          <span className="rounded-md border border-sky-500/30 bg-sky-500/10 px-2 py-1 text-[11px] font-medium text-sky-200">
            Motor vivo · no precomputed solo
          </span>
        </div>
        <L17Demo />
      </section>

      <p className="px-1 pb-2 text-center text-[11px] text-slate-500">
        KnowRise · gestión del conocimiento · L17 lab · fuentes REAL_PUBLIC / REFERENCE / SIMULATED / ASSUMPTION
      </p>
    </div>
  );
}
