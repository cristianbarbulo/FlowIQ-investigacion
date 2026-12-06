"use client";

import type { ScenarioDetail, ScenarioMeta, Source } from "@/lib/types";
import { SOURCE_STATUS, TMS_NOTE } from "@/lib/labels";
import { hours, num } from "@/lib/format";
import { Block, ClassBadge, Collapsible, Dot, ErrorNote, KV, Panel, PanelHeader } from "./ui";

const OVER_TOL = 1.1;

function SourceRow({ s }: { s: Source }) {
  const st = SOURCE_STATUS[s.status] ?? { label: s.status, tone: "neutral" as const };
  const note = s.kind === "tms" ? s.note || TMS_NOTE : s.note;
  return (
    <li className="py-2 first:pt-0 last:pb-0">
      <div className="flex items-start justify-between gap-2">
        <div className="flex min-w-0 items-center gap-1.5">
          <Dot tone={st.tone} />
          <span className="truncate text-[12.5px] font-medium text-slate-800">{s.name}</span>
        </div>
        <ClassBadge value={s.classification} />
      </div>
      <div className="mt-0.5 flex flex-wrap gap-x-2 pl-3 text-[11px] text-slate-500">
        <span>{st.label}</span>
        {s.n_records > 0 && <span className="tnum">{num(s.n_records)} registros</span>}
        <span>act. {s.last_update}</span>
      </div>
      {note && (
        <p className={`mt-0.5 pl-3 text-[11px] leading-snug ${s.kind === "tms" ? "text-amber-800" : "text-slate-600"}`}>
          {note}
        </p>
      )}
      <p className="truncate pl-3 font-mono text-[10px] text-slate-400" title={s.provenance}>
        {s.provenance}
      </p>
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
    <Panel className="h-full">
      <PanelHeader title="Fuentes y contexto" sub="Qué datos sostienen el diagnóstico" />
      <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
        <Block title="Fuentes conectadas" right={<span className="tnum text-[11px] text-slate-400">{sources.length}</span>}>
          {sourcesError ? (
            <ErrorNote message={`No se pudieron cargar las fuentes: ${sourcesError}`} />
          ) : (
            <ul className="divide-y divide-slate-100">
              {sources.map((s) => (
                <SourceRow key={s.source_id} s={s} />
              ))}
            </ul>
          )}
        </Block>

        <Block title="Operación" right={detail && <ClassBadge value="SIMULATED" />}>
          {meta && (
            <div className="mb-1.5">
              <p className="text-[12.5px] font-medium text-slate-800">{meta.title}</p>
              <p className="text-[11.5px] leading-snug text-slate-600">{meta.description}</p>
            </div>
          )}
          {detail && (
            <div className="divide-y divide-slate-50">
              <KV k="Escenario lab" v={<span className="font-mono">#{detail.lab_scenario_id}</span>} />
              <KV k="Familia" v={<span className="font-mono">{detail.family}</span>} />
              <KV k="Mecanismo (oculto al operador)" v={<span className="font-mono">{detail.mechanism}</span>} />
              <KV k="Supuesto vigente de descarga" v={hours(detail.belief_before.unload_h, 1)} />
              <KV k="Horizonte" v={hours(detail.before.horizon_h, 0)} />
              <KV k="Entregas (modelo vigente)" v={num(detail.before.deliveries)} />
              <KV k="Descarga media observada" v={hours(detail.before.mean_obs_unload_h, 3)} />
            </div>
          )}
          {detail && <p className="mt-1.5 text-[10.5px] text-slate-500">{detail.classification_env}</p>}
        </Block>

        <Block title="Evidencia: eventos de descarga" right={<ClassBadge value="SIMULATED" />}>
          {detail ? (
            <Collapsible
              title={
                <>
                  Muestra de <span className="tnum">{events.length}</span> de{" "}
                  <span className="tnum">{num(detail.n_unload_events_as_of_tdiag)}</span> eventos
                </>
              }
              right={
                over > 0 ? (
                  <span className="tnum text-[11px] text-amber-700">{over} &gt;10% sobre plan</span>
                ) : (
                  <span className="text-[11px] text-slate-400">dentro de ±10%</span>
                )
              }
            >
              <table className="tnum w-full text-[11px]">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-2 py-1 text-left font-medium">Inicio</th>
                    <th className="px-1 py-1 text-left font-medium">Pad</th>
                    <th className="px-1 py-1 text-right font-medium">Cam.</th>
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
                        <td className="px-1 py-0.5 font-mono">P{e.pad_id}</td>
                        <td className="px-1 py-0.5 text-right">{e.trucks_at_pad}</td>
                        <td className="px-1 py-0.5 text-right text-slate-500">{num(e.believed_unload_h, 2)}</td>
                        <td className={`px-2 py-0.5 text-right font-medium ${o ? "text-amber-700" : "text-slate-800"}`}>
                          {num(e.duration_h, 2)}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
              <p className="border-t border-slate-100 px-2 py-1 text-[10.5px] text-slate-500">
                Duraciones en horas. Plan = supuesto del modelo; Obs. = duración registrada por el simulador TMS.
              </p>
            </Collapsible>
          ) : (
            <div className="h-8 animate-pulse rounded bg-slate-100" />
          )}
        </Block>
      </div>
    </Panel>
  );
}
