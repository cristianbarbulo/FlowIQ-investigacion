"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type {
  CriteriaProfile,
  EvaluationRun,
  Experience,
  ScenarioDetail,
  Source,
} from "@/lib/types";
import { PROFILE_LABEL } from "@/lib/labels";
import { num, usd } from "@/lib/format";
import { ClassBadge, ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

function profileName(p: CriteriaProfile) {
  return PROFILE_LABEL[p.profile_id] ?? p.label ?? p.profile_id;
}

function parseNum(s: string): number | null {
  if (!s.trim()) return null;
  const n = Number(s.replace(",", "."));
  return Number.isFinite(n) ? n : null;
}

function Field({
  label,
  testId,
  value,
  onChange,
  step = "0.05",
  min,
  placeholder,
}: {
  label: string;
  testId: string;
  value: string;
  onChange: (v: string) => void;
  step?: string;
  min?: string;
  placeholder?: string;
}) {
  return (
    <label className="text-[12px]">
      <span className="mb-0.5 block text-[10.5px] uppercase tracking-wider text-slate-500">{label}</span>
      <input
        data-testid={testId}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        inputMode="decimal"
        step={step}
        min={min}
        placeholder={placeholder}
        className="tnum w-full rounded border border-slate-300 px-2 py-1.5 font-mono text-[13px] focus:border-petrol-700 focus:outline-none"
      />
    </label>
  );
}

export default function CaseWorkbench({
  scenarioId,
  detail,
  sources,
  experiences,
  onEvalRun,
}: {
  scenarioId: string;
  detail: ScenarioDetail;
  sources: Source[];
  experiences: Experience[];
  onEvalRun: (run: EvaluationRun | null) => void;
}) {
  const [profiles, setProfiles] = useState<CriteriaProfile[]>([]);
  const [profileId, setProfileId] = useState("");
  const [dayH, setDayH] = useState("0.5");
  const [nightH, setNightH] = useState("");
  const [positions, setPositions] = useState("2");
  const [stagger, setStagger] = useState("");
  const [safety, setSafety] = useState("");
  const [congestion, setCongestion] = useState("");
  const [crewOn, setCrewOn] = useState(false);
  const [crewStart, setCrewStart] = useState("24");
  const [crewEnd, setCrewEnd] = useState("28");
  const [crewPos, setCrewPos] = useState("1");
  const [rationale, setRationale] = useState("");
  const [steps, setSteps] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [loadingProfile, setLoadingProfile] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [run, setRun] = useState<EvaluationRun | null>(null);
  const [predict, setPredict] = useState<Record<string, unknown> | null>(null);

  const applyParams = useCallback((p: {
    unload_h: number;
    unload_night_h?: number | null;
    discharge_positions?: number;
    stagger_min_gap_h?: number | null;
    inventory_safety_stages?: number | null;
    congestion_per_truck_h?: number | null;
    crew_window_start_h?: number | null;
    crew_window_end_h?: number | null;
    crew_window_positions?: number | null;
  }) => {
    setDayH(String(p.unload_h));
    setNightH(p.unload_night_h != null ? String(p.unload_night_h) : "");
    setPositions(String(p.discharge_positions ?? 2));
    setStagger(p.stagger_min_gap_h != null ? String(p.stagger_min_gap_h) : "");
    setSafety(p.inventory_safety_stages != null ? String(p.inventory_safety_stages) : "");
    setCongestion(p.congestion_per_truck_h != null ? String(p.congestion_per_truck_h) : "");
    const on = p.crew_window_start_h != null && p.crew_window_end_h != null;
    setCrewOn(on);
    if (on) {
      setCrewStart(String(p.crew_window_start_h));
      setCrewEnd(String(p.crew_window_end_h));
      setCrewPos(String(p.crew_window_positions ?? 1));
    }
  }, []);

  const evaluateWith = useCallback(
    async (
      pid: string,
      p: {
        unload_h: number;
        unload_night_h?: number | null;
        discharge_positions?: number;
        stagger_min_gap_h?: number | null;
        inventory_safety_stages?: number | null;
        congestion_per_truck_h?: number | null;
        crew_window_start_h?: number | null;
        crew_window_end_h?: number | null;
        crew_window_positions?: number | null;
      },
    ) => {
      setBusy(true);
      setErr(null);
      setRun(null);
      try {
        const ev = await api.evaluate(scenarioId, {
          unload_h: p.unload_h,
          unload_night_h: p.unload_night_h ?? null,
          discharge_positions: p.discharge_positions ?? 2,
          stagger_min_gap_h: p.stagger_min_gap_h ?? null,
          inventory_safety_stages: p.inventory_safety_stages ?? null,
          congestion_per_truck_h: p.congestion_per_truck_h ?? null,
          crew_window_start_h: p.crew_window_start_h ?? null,
          crew_window_end_h: p.crew_window_end_h ?? null,
          crew_window_positions: p.crew_window_positions ?? null,
          profile_id: pid,
        });
        setRun(ev);
        onEvalRun(ev);
      } catch (e) {
        setErr(e instanceof Error ? e.message : String(e));
        setRun(null);
        onEvalRun(null);
      } finally {
        setBusy(false);
      }
    },
    [onEvalRun, scenarioId],
  );

  const loadProfile = useCallback(
    async (pid: string, andEval: boolean) => {
      if (!pid) return;
      setLoadingProfile(true);
      setErr(null);
      try {
        const rec = await api.criteriaRecommend(scenarioId, pid);
        applyParams(rec.case_params);
        setRationale(rec.rationale_style || "");
        setSteps(rec.reasoning_steps || []);
        if (andEval) await evaluateWith(pid, rec.case_params);
      } catch (e) {
        setErr(e instanceof Error ? e.message : String(e));
      } finally {
        setLoadingProfile(false);
      }
    },
    [applyParams, evaluateWith, scenarioId],
  );

  useEffect(() => {
    setRun(null);
    onEvalRun(null);
    setErr(null);
  }, [detail.demo_id, onEvalRun]);

  useEffect(() => {
    let alive = true;
    api
      .criteriaProfiles()
      .then((p) => {
        if (!alive) return;
        setProfiles(p.profiles);
        const first = p.profiles[0]?.profile_id || "";
        setProfileId(first);
      })
      .catch(() => alive && setProfiles([]));
    api
      .predict(scenarioId)
      .then((p) => alive && setPredict(p as unknown as Record<string, unknown>))
      .catch(() => alive && setPredict(null));
    return () => {
      alive = false;
    };
  }, [scenarioId]);

  useEffect(() => {
    if (!profileId) return;
    void loadProfile(profileId, true);
  }, [profileId, scenarioId]); // eslint-disable-line react-hooks/exhaustive-deps -- load on profile/scenario only

  async function evaluateCase() {
    const dayVal = parseNum(dayH);
    if (!profileId || dayVal == null || dayVal <= 0) return;
    const night = nightH.trim() === "" ? null : parseNum(nightH);
    const pos = parseNum(positions);
    const stag = stagger.trim() === "" ? null : parseNum(stagger);
    const saf = safety.trim() === "" ? null : parseNum(safety);
    const cong = congestion.trim() === "" ? null : parseNum(congestion);
    await evaluateWith(profileId, {
      unload_h: dayVal,
      unload_night_h: night,
      discharge_positions: pos != null ? Math.max(1, Math.round(pos)) : 2,
      stagger_min_gap_h: stag != null && stag > 0 ? stag : null,
      inventory_safety_stages: saf != null && saf > 0 ? saf : null,
      congestion_per_truck_h: cong != null && cong >= 0 ? cong : null,
      crew_window_start_h: crewOn ? parseNum(crewStart) : null,
      crew_window_end_h: crewOn ? parseNum(crewEnd) : null,
      crew_window_positions: crewOn ? (parseNum(crewPos) != null ? Math.round(parseNum(crewPos)!) : 1) : null,
    });
  }

  const econ = run?.economics;
  const before = run?.before;
  const after = run?.after;
  const audit = run?.audit;
  const canEval = Boolean(profileId && parseNum(dayH) != null && (parseNum(dayH) || 0) > 0);

  return (
    <div data-testid="case-workbench">
      <Panel className="min-w-0">
        <PanelHeader
          title="Caso único — datos directos por perfil"
          sub="Elegí perfil → se cargan sus parámetros → OR-Tools/SimPy evalúa. Criterio tipado (no red neuronal)."
        />
        <div className="space-y-4 p-4">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Datos del paquete</p>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {sources.map((s) => (
                <span
                  key={s.source_id}
                  className="inline-flex items-center gap-1.5 rounded border border-slate-200 bg-slate-50 px-2 py-1 text-[11px] text-slate-700"
                >
                  {s.name.split("—")[0].trim().slice(0, 28)}
                  <ClassBadge value={s.classification} />
                </span>
              ))}
            </div>
          </div>

          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              Perfil (carga automática de parámetros)
            </p>
            <div className="mt-1.5 grid gap-2 sm:grid-cols-2" data-testid="case-profiles">
              {profiles.map((p) => {
                const on = p.profile_id === profileId;
                return (
                  <label
                    key={p.profile_id}
                    className={`flex cursor-pointer items-start gap-2 rounded-md border px-3 py-2 text-[13px] ${
                      on ? "border-petrol-700 bg-petrol-50" : "border-slate-200 bg-white"
                    }`}
                  >
                    <input
                      type="radio"
                      name="engineer-profile"
                      className="mt-1 accent-petrol-800"
                      checked={on}
                      onChange={() => setProfileId(p.profile_id)}
                      data-testid={`profile-${p.profile_id}`}
                    />
                    <span>
                      <span className="font-semibold text-petrol-950">{profileName(p)}</span>
                      <span className="mt-0.5 block text-[11.5px] text-slate-500">
                        {p.primary_objective} · umbral {p.min_deviation_to_act}
                      </span>
                    </span>
                  </label>
                );
              })}
            </div>
            {(rationale || steps.length > 0) && (
              <div className="mt-2 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-[12px] text-slate-700" data-testid="profile-rationale">
                <p className="font-medium text-petrol-900">{rationale}</p>
                {steps.length > 0 && (
                  <ul className="mt-1 list-inside list-disc text-[11.5px] text-slate-600">
                    {steps.slice(0, 4).map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>

          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
              Parámetros operativos (editables)
            </p>
            <div className="mt-1.5 grid gap-3 sm:grid-cols-3" data-testid="case-params">
              <Field label="Descarga día (h)" testId="case-day-h" value={dayH} onChange={setDayH} min="0.05" />
              <Field label="Descarga noche (h)" testId="case-night-h" value={nightH} onChange={setNightH} placeholder="vacío = sin noche" />
              <Field label="Posiciones descarga" testId="case-positions" value={positions} onChange={setPositions} step="1" min="1" />
              <Field label="Escalonamiento (h)" testId="case-stagger" value={stagger} onChange={setStagger} placeholder="vacío = off" />
              <Field label="Stock preventivo (etapas)" testId="case-safety" value={safety} onChange={setSafety} placeholder="vacío = 0" />
              <Field label="Congestión (h/camión)" testId="case-congestion" value={congestion} onChange={setCongestion} placeholder="vacío = off" />
            </div>

            <div className="mt-3 rounded border border-slate-200 bg-slate-50/80 px-3 py-2" data-testid="case-crew">
              <label className="flex items-center gap-2 text-[12.5px] text-slate-800">
                <input
                  type="checkbox"
                  data-testid="case-crew-on"
                  checked={crewOn}
                  onChange={(e) => setCrewOn(e.target.checked)}
                  className="accent-petrol-800"
                />
                Ventana de cuadrilla (capacidad reducida)
              </label>
              {crewOn && (
                <div className="mt-2 grid gap-3 sm:grid-cols-3">
                  <Field label="Desde (h)" testId="case-crew-start" value={crewStart} onChange={setCrewStart} step="1" />
                  <Field label="Hasta (h)" testId="case-crew-end" value={crewEnd} onChange={setCrewEnd} step="1" />
                  <Field label="Posiciones en ventana" testId="case-crew-pos" value={crewPos} onChange={setCrewPos} step="1" min="1" />
                </div>
              )}
            </div>

            <div className="mt-3 flex flex-wrap items-center gap-3">
              <button
                type="button"
                data-testid="case-evaluate"
                disabled={busy || loadingProfile || !canEval}
                onClick={() => void evaluateCase()}
                className="inline-flex items-center gap-2 rounded-md bg-petrol-900 px-4 py-2 text-[13px] font-semibold text-white disabled:opacity-50"
              >
                {(busy || loadingProfile) && <Spinner />}
                {busy || loadingProfile ? "Evaluando…" : "Evaluar caso"}
              </button>
              <p className="text-[11.5px] text-slate-500">
                Al cambiar el perfil se recargan parámetros y se reevalúa solo.
              </p>
            </div>
          </div>

          {err && <ErrorNote message={err} />}

          {run && econ && (
            <div
              className="space-y-3 rounded-md border border-emerald-200 bg-emerald-50/40 px-3 py-3"
              data-testid="case-results"
            >
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <h3 className="text-[14px] font-semibold text-petrol-950">
                  Resultados · {PROFILE_LABEL[profileId] ?? profileId}
                </h3>
                <span className="text-[11px] text-slate-500" data-testid="result-mode">
                  {run.solver.name} · {run.solver.status_after ?? after?.last_solver_status ?? ""} · t=
                  {String(run.t_change ?? 0)}
                </span>
              </div>
              <div className="grid gap-2 sm:grid-cols-3">
                <div className="rounded border border-slate-200 bg-white px-3 py-2">
                  <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Beneficio neto</div>
                  <div
                    className={`tnum text-[20px] font-semibold ${econ.net_benefit > 0 ? "text-emerald-700" : "text-amber-800"}`}
                    data-testid="result-net"
                  >
                    {usd(econ.net_benefit)}
                  </div>
                </div>
                <div className="rounded border border-slate-200 bg-white px-3 py-2">
                  <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Costo prospectivo</div>
                  <div className="tnum text-[15px] font-medium text-slate-800" data-testid="result-cost">
                    {usd(before?.cost_prospective_usd ?? 0)} → {usd(after?.cost_prospective_usd ?? 0)}
                  </div>
                </div>
                <div className="rounded border border-slate-200 bg-white px-3 py-2">
                  <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Solver calls</div>
                  <div className="tnum text-[15px] font-medium text-slate-800" data-testid="result-calls">
                    {run.solver.calls_after ?? after?.solver_calls ?? "—"}
                  </div>
                </div>
              </div>
              <div className="grid gap-2 text-[12.5px] text-slate-700 sm:grid-cols-2" data-testid="result-ops">
                <p>
                  Creencia: día {num(run.belief_after.unload_h, 2)} h
                  {run.belief_after.unload_night_h != null ? ` · noche ${num(run.belief_after.unload_night_h, 2)} h` : " · sin noche"}
                  {" · "}pos {(run.belief_after as { discharge_positions?: number }).discharge_positions ?? "—"}
                </p>
                <p>
                  Etapas: <span data-testid="result-stages">{after?.stages_done ?? "—"}</span> hechas ·{" "}
                  {after?.stages_pending ?? "—"} pend. · idle{" "}
                  {after?.set_idle_h != null ? `${num(after.set_idle_h, 2)} h` : "—"}
                </p>
                <p>
                  Entregas: {after?.deliveries ?? "—"} · wait{" "}
                  {after?.truck_wait_h != null ? `${num(after.truck_wait_h, 1)} h` : "—"}
                </p>
                <p>
                  Antes: {before?.stages_done ?? "—"} et. · {usd(before?.cost_prospective_usd ?? 0)}
                </p>
              </div>
              {audit && (
                <details className="rounded border border-amber-200 bg-amber-50/50 px-3 py-2 text-[11.5px] text-amber-950">
                  <summary className="cursor-pointer font-medium">Auditoría late t_diag</summary>
                  <p className="mt-1 font-mono text-[11px]">
                    identical_ops=
                    {String((audit.late_prospective as Record<string, unknown> | undefined)?.identical_ops)}
                  </p>
                </details>
              )}
            </div>
          )}

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded border border-slate-200 bg-white px-3 py-2">
              <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Predict</p>
              <p className="mt-1 text-[12.5px] text-slate-700" data-testid="predict-summary">
                {predict
                  ? `riesgos ${String(predict.n_risks ?? "—")} · top ${String((predict.top_risk as Record<string, unknown> | null)?.signal ?? "ninguno")}`
                  : "sin señal"}
              </p>
            </div>
            <div className="rounded border border-slate-200 bg-white px-3 py-2">
              <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
                Memoria ({experiences.length})
              </p>
              <ul className="mt-1 max-h-24 space-y-1 overflow-auto" data-testid="experiences-list">
                {experiences.slice(0, 6).map((ex) => (
                  <li key={ex.id} className="text-[11.5px] text-slate-600">
                    {ex.id}
                    {ex.tags?.length ? ` · ${ex.tags.join(",")}` : ""}
                  </li>
                ))}
                {!experiences.length && <li className="text-[12px] text-slate-400">—</li>}
              </ul>
            </div>
          </div>
        </div>
      </Panel>
    </div>
  );
}
