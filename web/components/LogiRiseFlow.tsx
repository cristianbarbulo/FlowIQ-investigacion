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
  signal?: {
    pilot_reuse_min_pct?: number;
    regulation?: string;
    baseline_reuse_pct_press?: number;
    canon_usd_per_m3_vigente?: number;
    canon_usd_per_m3_enero_2027?: number;
  };
};

type Dataset = {
  id: string;
  kind: string;
  label: string;
  source: string;
  note?: string;
  used_for?: string;
  classification?: string;
  publisher?: string;
  n_calibration?: number;
  download_url?: string;
  file_local?: string;
  engine_fields?: string[];
  metrics_used_in_engine?: {
    wells_2025_vm?: number;
    agua_m3_median_2025?: number;
    engine_field?: string;
  };
};

const SOURCE_ORDER = [
  "adjunto_iv",
  "capitulo_iv_produccion",
  "registro_pozos_coords",
  "mapa_neuquen_instalaciones",
  "precio_gasoil_surtidor",
  "dolar_oficial_bcra",
  "osrm_routing",
  "disp_260_26",
];

function badgeClass(source: string) {
  if (source === "REAL_PUBLIC") return "border-emerald-400/50 bg-emerald-500/15 text-emerald-100";
  if (source === "REFERENCE") return "border-sky-400/40 bg-sky-500/10 text-sky-100";
  if (source === "TOOL") return "border-violet-400/40 bg-violet-500/10 text-violet-100";
  if (source === "SIMULATED" || source === "ASSUMPTION")
    return "border-amber-400/40 bg-amber-500/10 text-amber-100";
  if (source === "LAB" || source === "MIXED") return "border-slate-500 text-slate-300";
  return "border-slate-600 text-slate-300";
}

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

  const primary = SOURCE_ORDER.map((id) => datasets.find((d) => d.id === id)).filter(
    Boolean,
  ) as Dataset[];
  const simulated = datasets.filter((d) => d.kind === "simulated");
  const adj = datasets.find((d) => d.id === "adjunto_iv");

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
                reutilizable.
              </p>
            </div>
            <label className="flex w-full max-w-[240px] cursor-pointer items-center gap-2.5 rounded-xl border border-slate-600/80 bg-slate-900/90 px-3.5 py-3 text-[12px] text-slate-200 sm:w-auto">
              <input
                data-testid="logirise-collaborative"
                type="checkbox"
                checked={collaborative}
                onChange={(e) => setCollaborative(e.target.checked)}
                className="h-4 w-4 accent-emerald-500"
              />
              <span>
                <span className="block font-semibold text-white">PLUS colaborativo</span>
                <span className="block text-[11px] text-slate-400">
                  {collaborative ? "Solo mejor caso parecido" : "Uso interno org"}
                </span>
              </span>
            </label>
          </div>

          <p className="mt-5 rounded-xl border border-slate-700/60 bg-slate-950/40 px-3.5 py-2.5 text-[13px] text-slate-300">
            Desafío <span className="font-semibold text-white">L13</span>: pasar de ~3% a ≥10%/15% de reúso de
            flowback, con canon Neuquén (gasoil×BCRA) y trazabilidad Disp. 260/26.
          </p>

          <ol className="mt-4 grid gap-2 sm:grid-cols-4" data-testid="logirise-steps-strip">
            {[
              { n: 1, t: "Problema", d: "3% → 10% / 15%" },
              { n: 2, t: "Datasets", d: "6 fuentes + norma" },
              { n: 3, t: "Histórico", d: collaborative ? "REFERENCE" : "USA + piloto" },
              { n: 4, t: "Propuesta", d: "Destino + ficha" },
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

      {loadingMeta ? (
        <div className="flex items-center gap-2 text-[13px] text-slate-400">
          <Spinner /> Cargando fuentes L13…
        </div>
      ) : warn?.active ? (
        <div
          data-testid="logirise-early-warning"
          className="rounded-2xl border border-sky-400/35 bg-sky-500/10 px-5 py-4 text-sky-50"
          role="status"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-sky-300 px-2 py-0.5 text-[11px] font-bold uppercase text-slate-950">
              {warn.lead}
            </span>
            <span className="text-[12px] text-sky-100/80">
              USD {warn.signal?.canon_usd_per_m3_vigente ?? 4.5}/m³ →{" "}
              {warn.signal?.canon_usd_per_m3_enero_2027 ?? 5.41} ene-27 · meta ≥
              {warn.signal?.pilot_reuse_min_pct ?? 10}%
            </span>
          </div>
          <p className="mt-2 text-[15px] font-semibold text-white">{warn.title}</p>
          <p className="mt-1 text-[13px] text-sky-50/90">{warn.message}</p>
        </div>
      ) : null}

      <Panel data-testid="logirise-datasets">
        <PanelHeader
          title="2 · Datasets conectados"
          sub="Los 6 públicos/REFERENCE + OSRM + norma · abajo lo SIMULATED de la demo"
        />
        {adj?.metrics_used_in_engine?.agua_m3_median_2025 != null ? (
          <div
            data-testid="logirise-adjunto-iv"
            className="border-b border-emerald-500/25 bg-emerald-950/30 px-4 py-3 sm:px-5"
          >
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-md bg-emerald-400 px-2 py-0.5 text-[10px] font-bold uppercase text-slate-950">
                REAL_PUBLIC → DERIVED
              </span>
              <span className="text-[12px] text-emerald-100/90">Adjunto IV · demanda de agua por fractura</span>
            </div>
            <div className="mt-2 grid gap-2 sm:grid-cols-3">
              <div className="rounded-lg border border-emerald-500/20 bg-slate-950/50 px-3 py-2">
                <div className="text-[10px] uppercase text-slate-500">Pozos VM 2025</div>
                <div className="tnum text-[20px] font-semibold text-white">
                  {adj.metrics_used_in_engine.wells_2025_vm?.toLocaleString("es-AR")}
                </div>
              </div>
              <div className="rounded-lg border border-emerald-500/20 bg-slate-950/50 px-3 py-2">
                <div className="text-[10px] uppercase text-slate-500">Mediana m³/pozo</div>
                <div className="tnum text-[20px] font-semibold text-white">
                  {Math.round(adj.metrics_used_in_engine.agua_m3_median_2025).toLocaleString("es-AR")}
                </div>
              </div>
              <div className="rounded-lg border border-emerald-500/20 bg-slate-950/50 px-3 py-2">
                <div className="text-[10px] uppercase text-slate-500">Canon @ 4,50 USD/m³</div>
                <div className="tnum text-[18px] font-semibold text-white">
                  ~
                  {Math.round((adj.metrics_used_in_engine.agua_m3_median_2025 * 4.5) / 1000).toLocaleString(
                    "es-AR",
                  )}{" "}
                  mil USD/pozo
                </div>
              </div>
            </div>
          </div>
        ) : null}

        <div className="grid gap-px bg-slate-800 sm:grid-cols-2" data-testid="logirise-sources-grid">
          {primary.map((d) => (
            <div key={d.id} className="bg-slate-900 px-4 py-3" data-testid={`logirise-source-${d.id}`}>
              <div className="flex items-start justify-between gap-2">
                <div className="text-[13px] font-medium text-slate-100">{d.label}</div>
                <span
                  className={`shrink-0 rounded border px-1.5 py-0.5 font-mono text-[9.5px] uppercase tracking-wide ${badgeClass(d.source)}`}
                >
                  {d.source}
                </span>
              </div>
              {d.publisher ? <p className="mt-0.5 text-[10px] text-slate-500">{d.publisher}</p> : null}
              <p className="mt-1 text-[11.5px] leading-snug text-slate-300">{d.used_for || d.note}</p>
              {d.note && d.used_for && d.note !== d.used_for ? (
                <p className="mt-1 text-[11px] text-slate-500">{d.note}</p>
              ) : null}
              {d.download_url ? (
                <a
                  href={d.download_url}
                  target="_blank"
                  rel="noreferrer"
                  className="mt-1 inline-block text-[11px] text-emerald-300/90 hover:underline"
                >
                  Fuente ↗
                </a>
              ) : null}
            </div>
          ))}
        </div>

        {simulated.length ? (
          <div className="border-t border-slate-800 px-4 py-3">
            <div className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-amber-200/80">
              SIMULATED / ASSUMPTION (demo)
            </div>
            <div className="grid gap-2 sm:grid-cols-2">
              {simulated.map((d) => (
                <div key={d.id} className="rounded-lg border border-amber-500/20 bg-slate-950/60 px-3 py-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[12px] font-medium text-slate-200">{d.label}</span>
                    <span className={`rounded border px-1 py-0.5 font-mono text-[9px] ${badgeClass(d.source)}`}>
                      {d.source}
                    </span>
                  </div>
                  <p className="mt-0.5 text-[11px] text-slate-500">{d.used_for || d.note}</p>
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </Panel>

      <div className="grid gap-3 sm:grid-cols-3" data-testid="logirise-kpi">
        <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-300/80">Norte</div>
          <div className="mt-1 text-[15px] font-semibold text-white">Reúso ≥10% + trazabilidad</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Canon</div>
          <div className="mt-1 text-[15px] font-semibold text-white">Gasoil × BCRA → USD/m³</div>
        </div>
        <div className="rounded-xl border border-slate-700 bg-slate-900/80 px-4 py-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">Modo</div>
          <div className="mt-1 text-[15px] font-semibold text-white" data-testid="logirise-history-mode">
            {collaborative ? "Colaborativo" : "Interno"}
          </div>
        </div>
      </div>

      <section className="space-y-3" data-testid="logirise-engine-block">
        <div className="flex flex-wrap items-end justify-between gap-2 px-0.5">
          <div>
            <h2 className="font-[family-name:var(--font-display)] text-[18px] font-semibold text-white">
              Demo L13 · destinos de flowback
            </h2>
            <p className="mt-0.5 text-[13px] text-slate-400">Hoy 3% → 10% / 15% · OSRM-style km · registro 260/26</p>
          </div>
        </div>
        <L13Demo />
      </section>
    </div>
  );
}
