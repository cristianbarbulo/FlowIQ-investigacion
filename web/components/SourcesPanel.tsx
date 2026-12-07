"use client";

import { useState } from "react";
import type { ScenarioDetail, ScenarioMeta, Source } from "@/lib/types";
import { SOURCE_STATUS, TMS_NOTE } from "@/lib/labels";
import { hours, num } from "@/lib/format";
import { Block, ClassBadge, Collapsible, Dot, ErrorNote, KV, Panel, PanelHeader } from "./ui";

const OVER_TOL = 1.1;

const SOURCE_TITLE: Record<string, string> = {
  adjunto_iv: "Adjunto IV",
  calibration_vm: "Calibración",
  tms_exp: "Transporte (TMS)",
  inventory_exp: "Inventario",
  planning_exp: "Planificación",
  erp_exp: "ERP / costos",
  memory: "Memoria",
};

function SourceCard({ s }: { s: Source }) {
  const [open, setOpen] = useState(false);
  const st = SOURCE_STATUS[s.status] ?? { label: s.status, tone: "neutral" as const };
  const title = SOURCE_TITLE[s.source_id] ?? s.name;
  const note = s.kind === "tms" ? s.note || TMS_NOTE : s.note;
  return (
    <li className="rounded-lg border border-slate-200 bg-white">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="flex w-full items-start justify-between gap-2 px-2.5 py-2 text-left"
      >
        <div className="min-w-0">
          <div className="flex items-center gap-1.5">
            <Dot tone={st.tone} />
            <span className="truncate text-[12.5px] font-semibold text-slate-800">{title}</span>
          </div>
          <div className="mt-0.5 flex flex-wrap gap-x-2 pl-3 text-[11px] text-slate-500">
            <span>{st.label}</span>
            {s.n_records > 0 && <span className="tnum">{num(s.n_records)} reg.</span>}
          </div>
        </div>
        <ClassBadge value={s.classification} />
      </button>
      {open && (
        <div className="space-y-1 border-t border-slate-100 px-2.5 py-2 text-[11px] text-slate-600">
          <p>{s.name}</p>
          {note && <p className={s.kind === "tms" ? "text-amber-800" : ""}>{note}</p>}
          <p>Actualización: {s.last_update}</p>
          <p className="tech-detail break-all font-mono text-[10px] text-slate-400" title={s.provenance}>
            Procedencia: {s.provenance.length > 48 ? `${s.provenance.slice(0, 48)}…` : s.provenance}
          </p>
        </div>
      )}
    </li>
  );
}

export default function SourcesPanel({
  sources,
  sourcesError,
  meta,
  detail,
}: {
  sources: Source[];
  sourcesError: string | null;
  meta: ScenarioMeta | undefined;
  detail: ScenarioDetail | null;
}) {
  const events = detail?.unload_events_sample ?? [];
  const isOver = (e: { duration_h: number; believed_unload_h: number }) => e.duration_h > e.believed_unload_h * OVER_TOL;
  const over = events.filter(isOver).length;

  return (
    <Panel className="min-w-0">
      <PanelHeader
        title="Inventario de datos (solo lectura)"
        sub="Origen: demo/precomputed/demo_bundle.json vía API · tu único input libre está en el Paso 3"
      />
      <div className="scroll-thin max-h-[560px] overflow-y-auto sm:max-h-none">
        <div className="border-b border-slate-100 px-3 py-2.5 text-[12px] leading-relaxed text-slate-600">
          <p className="font-medium text-slate-800">¿Qué «cargamos» en esta demo?</p>
          <ul className="mt-1 list-inside list-disc space-y-0.5">
            <li>
              <span className="font-medium text-slate-700">Automático:</span> fuentes de abajo (reales + simuladas +
              tarifas) al iniciar la API.
            </li>
            <li>
              <span className="font-medium text-slate-700">Vos:</span> solo el criterio en español del Paso 3 (no Excel).
            </li>
          </ul>
        </div>
        <Block title="Fuentes del paquete" right={<span className="tnum text-[11px] text-slate-400">{sources.length}</span>}>
          {sourcesError ? (
            <ErrorNote message={`No se pudieron cargar las fuentes: ${sourcesError}`} />
          ) : (
            <ul className="space-y-1.5">
              {sources.map((s) => (
                <SourceCard key={s.source_id} s={s} />
              ))}
            </ul>
          )}
        </Block>

        <Block title="Contexto operativo" right={detail && <ClassBadge value="SIMULATED" />}>
          {meta && (
            <div className="mb-1.5">
              <p className="text-[12.5px] font-semibold text-slate-800">{meta.title}</p>
              <p className="text-[11.5px] leading-snug text-slate-600">{meta.description}</p>
            </div>
          )}
          {detail && (
            <div className="divide-y divide-slate-50">
              <KV k="Supuesto de descarga" v={hours(detail.belief_before.unload_h, 1)} />
              <KV k="Horizonte" v={hours(detail.before.horizon_h, 0)} />
              <KV k="Entregas" v={num(detail.before.deliveries)} />
              <KV k="Descarga media observada" v={hours(detail.before.mean_obs_unload_h, 3)} />
              <KV
                k="Evaluación vigente"
                v={<span className="text-petrol-800">Prospectiva (t diagnóstico)</span>}
              />
            </div>
          )}
        </Block>

        <Block title="Evidencia de descarga" right={<ClassBadge value="SIMULATED" />}>
          {detail ? (
            <Collapsible
              title={
                <>
                  Muestra <span className="tnum">{events.length}</span> /{" "}
                  <span className="tnum">{num(detail.n_unload_events_as_of_tdiag)}</span>
                </>
              }
              right={
                over > 0 ? (
                  <span className="tnum text-[11px] text-amber-700">{over} sobre plan</span>
                ) : (
                  <span className="text-[11px] text-slate-400">dentro de ±10%</span>
                )
              }
            >
              <table className="tnum w-full text-[11px]">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-2 py-1 text-left font-medium">Inicio</th>
                    <th className="px-1 py-1 text-right font-medium">Plan</th>
                    <th className="px-2 py-1 text-right font-medium">Obs.</th>
                  </tr>
                </thead>
                <tbody>
                  {events.map((e, i) => {
                    const o = isOver(e);
                    return (
                      <tr key={i} className="border-t border-slate-100">
                        <td className="px-2 py-0.5">{num(e.t_start, 2)} h</td>
                        <td className="px-1 py-0.5 text-right text-slate-500">{num(e.believed_unload_h, 2)}</td>
                        <td className={`px-2 py-0.5 text-right font-medium ${o ? "text-amber-700" : "text-slate-800"}`}>
                          {num(e.duration_h, 2)}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </Collapsible>
          ) : (
            <div className="h-8 animate-pulse rounded bg-slate-100" />
          )}
        </Block>
      </div>
    </Panel>
  );
}
