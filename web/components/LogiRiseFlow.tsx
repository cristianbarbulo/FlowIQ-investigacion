"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";
import L13Demo from "./L13Demo";

type EarlyWarning = {
  active: boolean;
  lead: string;
  title: string;
  message: string;
  operator_action: string;
  fracture_stop_risk: string;
  classification?: string;
  signal?: { pilot_reuse_min_pct?: number; regulation?: string; baseline_reuse_pct_press?: number };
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
  download_url?: string;
  file_local?: string;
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
      const [wRes, dRes] = await Promise.all([
        fetch(`${API_URL}/api/logirise/early-warning`, { cache: "no-store" }),
        fetch(`${API_URL}/api/logirise/datasets`, { cache: "no-store" }),
      ]);
      if (!wRes.ok || !dRes.ok) throw new Error("No se pudo cargar KnowRise meta");
      setWarn((await wRes.json()) as EarlyWarning);
      const dBody = (await dRes.json()) as { datasets: Dataset[] };
      setDatasets(dBody.datasets || []);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setLoadingMeta(false);
    }
  }, []);

  useEffect(() => {
    void loadMeta();
  }, [loadMeta]);

  return (
    <div className="space-y-5" data-testid="logirise-flow">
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
                    ? "Solo el mejor caso parecido (blend/km/outcome)"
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
                  d: "El próximo turno hereda destinos de lotes y el porqué, no un WhatsApp suelto.",
                },
                {
                  t: "Fatiga del operador",
                  d: "Casos parecidos (distancia, mezcla, timing) bajan la dependencia de memoria.",
                },
                {
                  t: "Renuncia o jubilación",
                  d: "La curva de aprendizaje del reúso queda en el sistema.",
                },
                {
                  t: "Crecimiento compartido",
                  d: "Un acierto documentado eleva a todos — y, si activás PLUS, entre empresas.",
                },
              ].map((x) => (
                <div key={x.t} className="rounded-xl border border-slate-700/80 bg-slate-950/55 px-3.5 py-3">
                  <div className="text-[13px] font-semibold text-white">{x.t}</div>
                  <p className="mt-1 text-[12px] leading-snug text-slate-400">{x.d}</p>
                </div>
              ))}
            </div>
          </div>

          <p className="mt-5 rounded-xl border border-slate-700/60 bg-slate-950/40 px-3.5 py-2.5 text-[13px] leading-relaxed text-slate-300">
            Desafío <span className="font-semibold text-white">L13</span>: a dónde va cada lote de flowback (reúso
            en pad cercano vs sumidero), con meta piloto <span className="font-semibold text-white">≥10%</span> y
            registro de trazabilidad (Disp. 260/26 / canon). La IA propone; el ingeniero de agua acepta o corrige.
          </p>

          <ol
            className="mt-4 grid gap-2 sm:grid-cols-4"
            data-testid="logirise-steps-strip"
            aria-label="Cuatro pasos KnowRise"
          >
            {[
              { n: 1, t: "Problema validado", d: "L13 · reúso flowback" },
              { n: 2, t: "Datasets", d: "Adjunto IV + pads demo" },
              { n: 3, t: "Histórico similar", d: collaborative ? "REFERENCE shareable" : "USA + piloto prensa" },
              { n: 4, t: "Propuesta + registro", d: "Destino lote · ficha" },
            ].map((s) => (
              <li
                key={s.n}
                data-testid={`logirise-step-${s.n}`}
                className="rounded-xl border border-slate-700/70 bg-slate-950/50 px-3 py-2.5"
              >
                <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-400/80">Paso {s.n}</div>
                <div className="mt-0.5 text-[13px] font-semibold text-white">{s.t}</div>
                <div className="text-[11px] text-slate-400">{s.d}</div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {err ? <ErrorNote message={err} /> : null}

      {loadingMeta ? (
        <div className="flex items-center gap-2 text-[13px] text-slate-400">
          <Spinner /> Cargando contexto L13…
        </div>
      ) : warn?.active ? (
        <div
          data-testid="logirise-early-warning"
          className="rounded-2xl border border-sky-400/35 bg-sky-500/10 px-5 py-4 text-sky-50"
          role="status"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-sky-300 px-2 py-0.5 text-[11px] font-bold uppercase tracking-wide text-slate-950">
              {warn.lead}
            </span>
            <span className="rounded-md border border-sky-400/40 px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide text-sky-100">
              {warn.classification || "REFERENCE"}
            </span>
            {warn.signal?.pilot_reuse_min_pct != null ? (
              <span className="text-[12px] text-sky-100/80">
                Meta ≥{warn.signal.pilot_reuse_min_pct}% · hoy ~{warn.signal.baseline_reuse_pct_press ?? 3}%
              </span>
            ) : null}
          </div>
          <p className="mt-2 text-[15px] font-semibold text-white">{warn.title}</p>
          <p className="mt-1 text-[13px] leading-relaxed text-sky-50/90">{warn.message}</p>
          <p className="mt-2 text-[12px] text-sky-100/75">{warn.operator_action}</p>
        </div>
      ) : null}

      <Panel data-testid="logirise-datasets">
        <PanelHeader title="2 · Datasets conectados" sub="Solo fuentes L13 · sin Waze/Maps/clima de arena" />
        {(() => {
          const l13 = datasets.find((d) => d.id === "l13_water_reuse");
          const adj = datasets.find((d) => d.id === "adjunto_iv");
          const others = datasets.filter((d) => d.id !== "l13_water_reuse" && d.id !== "adjunto_iv");
          return (
            <div className="space-y-0">
              {l13 ? (
                <div
                  data-testid="logirise-l13-kit"
                  className="border-b border-emerald-500/30 bg-gradient-to-br from-emerald-950/50 via-slate-900 to-slate-950 px-4 py-4 sm:px-5"
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-md bg-emerald-400 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-slate-950">
                      L13 KIT
                    </span>
                    <span className="rounded-md border border-emerald-400/40 px-1.5 py-0.5 font-mono text-[10px] text-emerald-200">
                      {l13.classification || "MIXED"}
                    </span>
                  </div>
                  <h3 className="mt-2 text-[16px] font-semibold text-white">{l13.label}</h3>
                  <p className="mt-1 text-[12.5px] text-slate-300">
                    <code className="text-emerald-200/90">{l13.file_local || "demo/datasets/l13_water_reuse.json"}</code>
                    {" · "}
                    {l13.n_calibration ?? "—"} pads demo
                  </p>
                  <p className="mt-2 text-[12px] leading-relaxed text-slate-300">{l13.note}</p>
                  <div className="mt-3 flex flex-wrap gap-1">
                    {(l13.fields_in_csv_examples || []).map((f) => (
                      <span
                        key={f}
                        className="rounded border border-slate-600 bg-slate-950/70 px-1.5 py-0.5 font-mono text-[10px] text-slate-300"
                      >
                        {f}
                      </span>
                    ))}
                  </div>
                </div>
              ) : null}

              {adj ? (
                <div
                  data-testid="logirise-adjunto-iv"
                  className="border-b border-slate-800 bg-slate-950/40 px-4 py-3.5 sm:px-5"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-md bg-emerald-400/90 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-slate-950">
                          REAL_PUBLIC
                        </span>
                        <span className="text-[11px] text-slate-400">fuente de agua_inyectada_m3</span>
                      </div>
                      <h3 className="mt-1.5 text-[14px] font-semibold text-white">{adj.label}</h3>
                      <p className="mt-1 text-[12px] text-slate-400">
                        {adj.publisher || "datos.energia.gob.ar"} ·{" "}
                        {adj.n_calibration?.toLocaleString("es-AR") ?? "—"} pozos calibrados · campo clave{" "}
                        <code className="text-emerald-200">agua_inyectada_m3</code>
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
                  <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
                    No inventamos: {(adj.not_in_dataset || []).slice(0, 3).join(" · ")}
                  </p>
                </div>
              ) : null}

              <div className="grid gap-px bg-slate-800 sm:grid-cols-2">
                {others.map((d) => (
                  <div key={d.id} className="bg-slate-900 px-4 py-3">
                    <div className="flex items-start justify-between gap-2">
                      <div className="text-[13px] font-medium text-slate-100">{d.label}</div>
                      <span className="shrink-0 rounded border border-slate-600 px-1.5 py-0.5 font-mono text-[9.5px] uppercase tracking-wide text-slate-300">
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

      <div className="grid gap-3 sm:grid-cols-3" data-testid="logirise-kpi">
        <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-300/80">Norte knowledge</div>
          <div className="mt-1 text-[15px] font-semibold text-white">Reúso ≥10% con trazabilidad</div>
          <div className="text-[11px] text-emerald-100/70">canon · Disp. 260/26 · curva de aprendizaje</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Restricción</div>
          <div className="mt-1 text-[15px] font-semibold text-white">No frenar la fractura</div>
          <div className="text-[11px] text-slate-400">calidad/mezcla la confirma campo</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Modo</div>
          <div className="mt-1 text-[15px] font-semibold text-white" data-testid="logirise-history-mode">
            {collaborative ? "Modo colaborativo" : "Modo interno"}
          </div>
          <div className="text-[11px] text-slate-400">
            {collaborative ? "REFERENCE shareable" : "historia empieza con ustedes"}
          </div>
        </div>
      </div>

      <section className="space-y-3" data-testid="logirise-engine-block">
        <div className="flex flex-wrap items-end justify-between gap-2 px-0.5">
          <div>
            <h2 className="font-[family-name:var(--font-display)] text-[18px] font-semibold text-white">
              Demo L13 · destinos de flowback
            </h2>
            <p className="mt-0.5 text-[13px] text-slate-400">
              Proponer → aceptar/corregir → registro de trazabilidad (Disp. 260/26).
            </p>
          </div>
          <span className="rounded-md border border-emerald-500/30 bg-emerald-500/10 px-2 py-1 text-[11px] font-medium text-emerald-200">
            Vaca Muerta Build · L13
          </span>
        </div>
        <L13Demo />
      </section>

      <p className="px-1 pb-2 text-center text-[11px] text-slate-500">
        KnowRise · L13 · Adjunto IV REAL_PUBLIC · coords/lotes SIMULATED·ASSUMPTION · tarifas REFERENCE/ASSUMPTION
      </p>
    </div>
  );
}
