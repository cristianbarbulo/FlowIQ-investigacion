"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { API_URL, api } from "@/lib/api";
import type { CriteriaCompare, CriteriaProfile } from "@/lib/types";
import { PROFILE_LABEL } from "@/lib/labels";
import { num, pct, usd } from "@/lib/format";
import { Block, ErrorNote, Panel, Spinner } from "./ui";

function profileName(id: string, label?: string) {
  return PROFILE_LABEL[id] ?? label ?? id;
}

function stratLabel(s: unknown): string {
  if (!s || s === "keep_model") return "Mantener modelo";
  if (typeof s === "string") return s;
  const o = s as Record<string, unknown>;
  const parts: string[] = [];
  if (o.unload_h != null) parts.push(`día ${o.unload_h} h`);
  if (o.unload_night_h != null) parts.push(`noche ${o.unload_night_h} h`);
  if (o.reason) parts.push(String(o.reason));
  return parts.join(" · ") || "cambio propuesto";
}

function CustomStrategyBox({ scenarioId }: { scenarioId: string }) {
  const [text, setText] = useState("Probar descarga más lenta de noche");
  const [draft, setDraft] = useState<Record<string, unknown> | null>(null);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const preview = async () => {
    setBusy(true);
    setErr(null);
    try {
      const r = await fetch(`${API_URL}/api/criteria/custom`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          scenario_id: scenarioId,
          label: "Perfil personalizado",
          hypothesis_text: text,
          confirm: false,
        }),
      });
      if (!r.ok) throw new Error(await r.text());
      setDraft(await r.json());
      setResult(null);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const confirm = async () => {
    setBusy(true);
    setErr(null);
    try {
      const change = (draft?.proposed_change || {}) as Record<string, number>;
      const r = await fetch(`${API_URL}/api/criteria/custom`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          scenario_id: scenarioId,
          label: "Perfil personalizado",
          hypothesis_text: text,
          unload_h: change.unload_h ?? null,
          unload_night_h: change.unload_night_h ?? null,
          confirm: true,
        }),
      });
      if (!r.ok) throw new Error(await r.text());
      setResult(await r.json());
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="rounded border border-slate-200 bg-slate-50 px-2 py-2">
      <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
        Criterio humano abierto (SIMULATED parsing)
      </p>
      <div className="mt-1 flex flex-wrap gap-2">
        <input
          className="min-w-[280px] flex-1 rounded border border-slate-200 px-2 py-1 text-[12px]"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Hipótesis o estrategia…"
        />
        <button
          type="button"
          className="rounded border border-slate-300 bg-white px-2 py-1 text-[11px]"
          onClick={preview}
          disabled={busy}
        >
          Interpretar
        </button>
        <button
          type="button"
          className="rounded bg-petrol-900 px-2 py-1 text-[11px] text-white disabled:opacity-40"
          onClick={confirm}
          disabled={busy || !draft || draft.status === "unsupported_or_ambiguous"}
        >
          Confirmar y evaluar
        </button>
      </div>
      {err && <p className="mt-1 text-[11px] text-red-700">{err}</p>}
      {draft && (
        <div className="mt-1 rounded border border-slate-200 bg-white px-2 py-1.5 text-[11px] text-slate-700">
          <div>
            Estado: <span className="font-medium">{String(draft.status ?? "—")}</span>
          </div>
          <div>
            Cambio interpretado:{" "}
            <span className="font-medium">
              {draft.proposed_change && Object.keys(draft.proposed_change as object).length
                ? stratLabel(draft.proposed_change)
                : "mantener modelo / sin cambio"}
            </span>
          </div>
          {typeof draft.note === "string" && <p className="mt-0.5 text-slate-500">{draft.note}</p>}
        </div>
      )}
      {result && (
        <p className="mt-1 text-[11px] text-emerald-800">
          Evaluación con el mismo OR-Tools registrada. Revisá el beneficio neto en los indicadores
          superiores (horizonte prospectivo).
        </p>
      )}
    </div>
  );
}

export default function CriteriaComparator({ scenarioId }: { scenarioId: string }) {
  const [open, setOpen] = useState(true);
  const [data, setData] = useState<CriteriaCompare | null>(null);
  const [profiles, setProfiles] = useState<CriteriaProfile[]>([]);
  const [disclaimer, setDisclaimer] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [liveLoading, setLiveLoading] = useState(false);
  const [selected, setSelected] = useState<string[]>([]);
  const [objOverride, setObjOverride] = useState<string>("");

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    Promise.all([api.criteriaProfiles(), api.criteriaCompare(scenarioId)])
      .then(([p, c]) => {
        setProfiles(p.profiles);
        setDisclaimer(p.disclaimer);
        setData(c);
        setSelected(c.runs.map((r) => r.profile_id));
      })
      .catch((e) => setError(e instanceof Error ? e.message : String(e)))
      .finally(() => setLoading(false));
  }, [scenarioId]);

  useEffect(() => {
    load();
  }, [load]);

  const rerun = async () => {
    setLiveLoading(true);
    setError(null);
    try {
      const c = await api.criteriaCompareLive(
        scenarioId,
        selected.length ? selected : undefined,
        objOverride || undefined,
      );
      setData(c);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLiveLoading(false);
    }
  };

  const answers = data?.answers;
  const tradeoffs = data?.comparison?.tradeoffs ?? [];
  const tableRows = useMemo(() => data?.runs ?? [], [data]);

  return (
    <section className="shrink-0 border-t border-slate-200 bg-white px-3 py-2">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="flex w-full items-center justify-between gap-3 text-left"
      >
        <div>
          <h2 className="text-[13px] font-semibold tracking-tight text-petrol-900">
            Inteligencia colectiva — criterios y experiencias
          </h2>
          <p className="text-[11px] text-slate-500">
            Misma evidencia · distintos criterios · mismo optimizador · sin ranking de personas
          </p>
        </div>
        <span className="text-[11px] text-petrol-700">{open ? "Ocultar" : "Mostrar"}</span>
      </button>

      {open && (
        <div className="mt-2 max-h-[42vh] space-y-2 overflow-y-auto scroll-thin">
          <p className="rounded border border-amber-200 bg-amber-50 px-2 py-1.5 text-[11px] text-amber-950">
            {disclaimer ||
              "Perfiles computacionales SIMULADOS. No representan ingenieros reales. Preferencias ≠ restricciones duras."}
          </p>

          {error && <ErrorNote message={error} />}
          {loading || !data ? (
            <div className="flex items-center gap-2 py-4 text-[12px] text-slate-500">
              <Spinner /> Cargando comparación…
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-end gap-2">
                {profiles.map((p) => {
                  const on = selected.includes(p.profile_id);
                  return (
                    <label
                      key={p.profile_id}
                      className={`flex cursor-pointer items-center gap-1.5 rounded border px-2 py-1 text-[11px] ${
                        on ? "border-petrol-700 bg-petrol-50" : "border-slate-200 bg-slate-50"
                      }`}
                    >
                      <input
                        type="checkbox"
                        checked={on}
                        onChange={() =>
                          setSelected((s) =>
                            on ? s.filter((x) => x !== p.profile_id) : [...s, p.profile_id],
                          )
                        }
                      />
                      <span className="font-medium text-slate-800">{profileName(p.profile_id, p.label)}</span>
                      <span className="rounded bg-slate-200 px-1 font-mono text-[9px] uppercase text-slate-600">
                        {p.primary_objective}
                      </span>
                    </label>
                  );
                })}
                <label className="text-[11px] text-slate-600">
                  Override objetivo (demo)
                  <select
                    className="ml-1 rounded border border-slate-200 px-1 py-0.5"
                    value={objOverride}
                    onChange={(e) => setObjOverride(e.target.value)}
                  >
                    <option value="">(sin override)</option>
                    <option value="continuity">continuity</option>
                    <option value="cost">cost</option>
                    <option value="compliance">compliance</option>
                    <option value="balanced">balanced</option>
                  </select>
                </label>
                <button
                  type="button"
                  onClick={rerun}
                  disabled={liveLoading}
                  className="rounded bg-petrol-900 px-3 py-1 text-[11px] font-medium text-white disabled:opacity-50"
                >
                  {liveLoading ? "Evaluando…" : "Reejecutar evaluación"}
                </button>
              </div>

              <CustomStrategyBox scenarioId={scenarioId} />

              <div className="grid gap-2 lg:grid-cols-2">
                <Panel className="p-0">
                  <Block title="1–3 · Compartido, criterios y estrategias">
                    <p className="mb-1 text-[11px] text-slate-600">
                      Eventos compartidos: {data.shared_observation_n} · Optimizador: {data.optimizer}
                    </p>
                    <ul className="space-y-1 text-[11px]">
                      {(answers?.["2_different_criteria"] || []).map((c) => {
                        const strat = (answers?.["3_strategies"] || []).find(
                          (s) => s.profile_id === c.profile_id,
                        );
                        return (
                          <li key={c.profile_id} className="rounded border border-slate-100 px-2 py-1">
                            <span className="font-medium text-petrol-900">{profileName(c.profile_id)}</span>
                            {" · "}objetivo {c.objective} · umbral {c.threshold}
                            <div className="text-slate-600">Estrategia: {stratLabel(strat?.strategy)}</div>
                            <div className="text-slate-500">
                              pesos cont/cost/comp: {c.weights.continuity}/{c.weights.cost}/
                              {c.weights.compliance}
                            </div>
                          </li>
                        );
                      })}
                    </ul>
                  </Block>
                </Panel>

                <Panel className="p-0">
                  <Block title="4–5 · Resultados y restricciones">
                    <div className="overflow-x-auto">
                      <table className="w-full text-left text-[11px]">
                        <thead className="text-slate-500">
                          <tr>
                            <th className="py-1 pr-2">Perfil</th>
                            <th className="py-1 pr-2">Costo prospectivo</th>
                            <th className="py-1 pr-2">Idle set</th>
                            <th className="py-1 pr-2">Pend.</th>
                            <th className="py-1">Restricciones</th>
                          </tr>
                        </thead>
                        <tbody>
                          {tableRows.map((r) => (
                            <tr key={r.profile_id} className="border-t border-slate-100">
                              <td className="py-1 pr-2 font-medium">{profileName(r.profile_id, r.label)}</td>
                              <td className="tnum py-1 pr-2">
                                {usd(r.metrics.cost_prospective_usd ?? r.metrics.cost_with_pending_usd)}
                              </td>
                              <td className="tnum py-1 pr-2">{num(r.metrics.set_idle_h, 2)} h</td>
                              <td className="tnum py-1 pr-2">{r.metrics.stages_pending}</td>
                              <td className="py-1">
                                {r.score.constraints_ok ? (
                                  <span className="text-emerald-700">OK</span>
                                ) : (
                                  <span className="text-red-700">Violación</span>
                                )}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    {tradeoffs.length > 0 && (
                      <p className="mt-2 rounded border border-amber-200 bg-amber-50 px-2 py-1 text-[11px] text-amber-950">
                        {tradeoffs[0].message}
                      </p>
                    )}
                  </Block>
                </Panel>
              </div>

              <div className="grid gap-2 lg:grid-cols-3">
                <Panel className="p-0">
                  <Block title="6–7 · Conocimiento / qué investigar">
                    <ul className="space-y-1 text-[11px] text-slate-700">
                      {(answers?.["6_new_knowledge"] || []).map((k) => (
                        <li key={k.profile_id}>
                          <span className="font-medium">{profileName(k.profile_id)}</span>:{" "}
                          {k.positive ? "candidato positivo" : "abstención / negativo útil"} —{" "}
                          {stratLabel(k.strategy)}
                        </li>
                      ))}
                    </ul>
                    <p className="mt-2 text-[11px] text-petrol-900">
                      Investigar:{" "}
                      <strong>
                        {answers?.["7_worth_investigating"]?.profile_id
                          ? profileName(answers["7_worth_investigating"].profile_id)
                          : "—"}
                      </strong>
                      {answers?.["7_worth_investigating"]?.reason
                        ? ` — ${answers["7_worth_investigating"].reason}`
                        : ""}
                    </p>
                  </Block>
                </Panel>

                <Panel className="p-0">
                  <Block title="8–9 · Aplicabilidad y mejora futura">
                    <p className="text-[11px] text-slate-700">
                      Mejora potencial vs baseline (prospectivo):{" "}
                      <span
                        className={`tnum font-semibold ${
                          data.future_decision_potential.potential_improvement_usd > 0
                            ? "text-emerald-800"
                            : "text-amber-800"
                        }`}
                      >
                        {usd(data.future_decision_potential.potential_improvement_usd)} (
                        {pct(data.future_decision_potential.potential_improvement_pct)})
                      </span>
                    </p>
                    <p className="mt-1 text-[11px] text-slate-500">
                      Deja de aplicar si cambia el material, cae la desviación, se violan restricciones
                      duras, o una estrategia posterior demuestra mejor utilidad bajo el mismo objetivo.
                    </p>
                  </Block>
                </Panel>

                <Panel className="p-0">
                  <Block title="10 · Memoria colectiva (borrador)">
                    <ul className="max-h-28 space-y-1 overflow-y-auto text-[11px] scroll-thin">
                      {(answers?.["10_collective_memory"] || []).map((m) => (
                        <li key={m.experience_draft_id} className="border-b border-slate-50 pb-1">
                          <span className="font-medium text-slate-700">
                            {profileName(m.profile_id)}
                          </span>
                          <div>
                            {stratLabel(m.decision)} · {usd(m.outcome_cost)}
                          </div>
                        </li>
                      ))}
                    </ul>
                    <p className="mt-1 text-[10px] text-slate-500">
                      {data.comparison.supersession_policy}
                    </p>
                  </Block>
                </Panel>
              </div>

              <Panel className="p-0">
                <Block title="Aprendizaje entre campañas (experimento)">
                  <p className="mb-2 text-[11px] text-slate-600">
                    ¿El conocimiento de una campaña mejora la siguiente? Evidencia de laboratorio — no
                    curva artificial. Ver LEARNING_ACROSS_CAMPAIGNS_RESULTS.md.
                  </p>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src="/charts/learning_across_campaigns.png"
                    alt="Aprendizaje acumulativo entre campañas"
                    className="max-h-48 w-full rounded border border-slate-200 object-contain bg-white"
                  />
                </Block>
              </Panel>
            </>
          )}
        </div>
      )}
    </section>
  );
}
