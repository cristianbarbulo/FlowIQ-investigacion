"use client";

import { useEffect, useMemo, useState } from "react";
import { api } from "@/lib/api";
import type {
  CriteriaCompare,
  CriteriaProfile,
  EvaluationRun,
  ScenarioDetail,
  Source,
} from "@/lib/types";
import { PROFILE_LABEL } from "@/lib/labels";
import { num, usd } from "@/lib/format";
import { ClassBadge, ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

function profileName(p: CriteriaProfile) {
  return PROFILE_LABEL[p.profile_id] ?? p.label ?? p.profile_id;
}

function parseH(s: string): number | null {
  if (!s.trim()) return null;
  const n = Number(s.replace(",", "."));
  return Number.isFinite(n) && n > 0 ? n : null;
}

export default function CaseWorkbench({
  scenarioId,
  detail,
  sources,
  onEvalRun,
}: {
  scenarioId: string;
  detail: ScenarioDetail;
  sources: Source[];
  onEvalRun: (run: EvaluationRun | null) => void;
}) {
  const [profiles, setProfiles] = useState<CriteriaProfile[]>([]);
  const [profileId, setProfileId] = useState<string>("");
  const [dayH, setDayH] = useState("0.5");
  const [nightH, setNightH] = useState("1.15");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [run, setRun] = useState<EvaluationRun | null>(null);
  const [compare, setCompare] = useState<CriteriaCompare | null>(null);

  useEffect(() => {
    const after = detail.belief_after;
    setDayH(String(after.unload_h ?? 0.5));
    setNightH(after.unload_night_h != null ? String(after.unload_night_h) : "");
    setRun(null);
    setCompare(null);
    onEvalRun(null);
    setErr(null);
  }, [detail.demo_id, detail.belief_after.unload_h, detail.belief_after.unload_night_h, onEvalRun]);

  useEffect(() => {
    let alive = true;
    api
      .criteriaProfiles()
      .then((p) => {
        if (!alive) return;
        setProfiles(p.profiles);
        setProfileId((cur) => cur || p.profiles[0]?.profile_id || "");
      })
      .catch(() => alive && setProfiles([]));
    return () => {
      alive = false;
    };
  }, []);

  const dayVal = parseH(dayH);
  const nightVal = nightH.trim() === "" ? null : parseH(nightH);
  const canEval = Boolean(profileId && dayVal);

  const selectedRun = useMemo(
    () => compare?.runs.find((r) => r.profile_id === profileId) ?? null,
    [compare, profileId],
  );

  async function evaluateCase() {
    if (!canEval || dayVal == null) return;
    setBusy(true);
    setErr(null);
    try {
      const [ev, cmp] = await Promise.all([
        api.evaluate(scenarioId, dayVal, nightVal),
        api.criteriaCompareLive(scenarioId, [profileId]),
      ]);
      setRun(ev);
      setCompare(cmp);
      onEvalRun(ev);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
      setRun(null);
      setCompare(null);
      onEvalRun(null);
    } finally {
      setBusy(false);
    }
  }

  const econ = run?.economics;
  const before = run?.before;
  const after = run?.after;

  return (
    <div data-testid="case-workbench">
    <Panel className="min-w-0">
      <PanelHeader
        title="Caso único — configurar y evaluar"
        sub="Elegí perfil, ajustá horas de descarga y evaluá. Un solo botón. Inteligencia colectiva + OR-Tools."
      />
      <div className="space-y-4 p-4">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Datos del paquete (solo lectura)</p>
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
            {!sources.length && <span className="text-[12px] text-slate-400">Cargando fuentes…</span>}
          </div>
        </div>

        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">Perfil de ingeniero (simulado)</p>
          <div className="mt-1.5 grid gap-2 sm:grid-cols-2" data-testid="case-profiles">
            {profiles.map((p) => {
              const on = p.profile_id === profileId;
              return (
                <label
                  key={p.profile_id}
                  className={`flex cursor-pointer items-start gap-2 rounded-md border px-3 py-2 text-[13px] ${
                    on ? "border-petrol-700 bg-petrol-50" : "border-slate-200 bg-white hover:border-slate-300"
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
                      objetivo {p.primary_objective} · umbral {p.min_deviation_to_act}
                    </span>
                  </span>
                </label>
              );
            })}
          </div>
        </div>

        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">
            Horas de descarga (supuesto operativo)
          </p>
          <div className="mt-1.5 flex flex-wrap items-end gap-3">
            <label className="text-[12px]">
              <span className="mb-0.5 block text-[10.5px] uppercase tracking-wider text-slate-500">Día (h)</span>
              <input
                data-testid="case-day-h"
                value={dayH}
                onChange={(e) => setDayH(e.target.value)}
                inputMode="decimal"
                className="tnum w-24 rounded border border-slate-300 px-2 py-1.5 font-mono text-[13px] focus:border-petrol-700 focus:outline-none"
              />
            </label>
            <label className="text-[12px]">
              <span className="mb-0.5 block text-[10.5px] uppercase tracking-wider text-slate-500">Noche (h)</span>
              <input
                data-testid="case-night-h"
                value={nightH}
                onChange={(e) => setNightH(e.target.value)}
                inputMode="decimal"
                placeholder="opcional"
                className="tnum w-24 rounded border border-slate-300 px-2 py-1.5 font-mono text-[13px] focus:border-petrol-700 focus:outline-none"
              />
            </label>
            <button
              type="button"
              data-testid="case-evaluate"
              disabled={busy || !canEval}
              onClick={evaluateCase}
              className="inline-flex items-center gap-2 rounded-md bg-petrol-900 px-4 py-2 text-[13px] font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
            >
              {busy && <Spinner />}
              {busy ? "Evaluando…" : "Evaluar caso"}
            </button>
          </div>
          <p className="mt-1 text-[11.5px] text-slate-500">
            Vigente en escenario: día {num(detail.belief_before.unload_h, 2)} h
            {detail.belief_before.unload_night_h != null
              ? ` · noche ${num(detail.belief_before.unload_night_h, 2)} h`
              : ""}
            . No es carga de archivos: son parámetros del modelo.
          </p>
        </div>

        {err && <ErrorNote message={err} />}

        {run && econ && (
          <div
            className="space-y-3 rounded-md border border-emerald-200 bg-emerald-50/40 px-3 py-3"
            data-testid="case-results"
          >
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h3 className="text-[14px] font-semibold text-petrol-950">Resultados del caso</h3>
              <span className="text-[11px] text-slate-500">
                {run.solver.name} · {run.solver.status_after ?? after?.last_solver_status ?? ""}
              </span>
            </div>
            <div className="grid gap-2 sm:grid-cols-3">
              <div className="rounded border border-slate-200 bg-white px-3 py-2">
                <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Beneficio neto</div>
                <div className={`tnum text-[20px] font-semibold ${econ.net_benefit > 0 ? "text-emerald-700" : "text-amber-800"}`}>
                  {usd(econ.net_benefit)}
                </div>
              </div>
              <div className="rounded border border-slate-200 bg-white px-3 py-2">
                <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Costo prospectivo</div>
                <div className="tnum text-[15px] font-medium text-slate-800">
                  {usd(before?.cost_prospective_usd ?? 0)} → {usd(after?.cost_prospective_usd ?? 0)}
                </div>
              </div>
              <div className="rounded border border-slate-200 bg-white px-3 py-2">
                <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Solver calls</div>
                <div className="tnum text-[15px] font-medium text-slate-800">
                  {run.solver.calls_after ?? after?.solver_calls ?? "—"}
                </div>
              </div>
            </div>
            <div className="grid gap-2 text-[12.5px] text-slate-700 sm:grid-cols-2">
              <p>
                Descarga aplicada: día <span className="font-mono">{num(run.belief_after.unload_h, 2)}</span> h
                {run.belief_after.unload_night_h != null
                  ? ` · noche ${num(run.belief_after.unload_night_h, 2)} h`
                  : ""}
              </p>
              <p>
                Etapas: {after?.stages_done ?? "—"} hechas · {after?.stages_pending ?? "—"} pendientes · idle set{" "}
                {after?.set_idle_h != null ? `${num(after.set_idle_h, 2)} h` : "—"}
              </p>
            </div>
            {selectedRun && (
              <div className="rounded border border-slate-200 bg-white px-3 py-2 text-[12.5px] text-slate-700">
                <p className="font-medium text-petrol-900">
                  Perfil {PROFILE_LABEL[selectedRun.profile_id] ?? selectedRun.label}
                </p>
                <p className="mt-0.5 text-slate-600">
                  Clasificación oportunidad: {selectedRun.opportunity?.classification ?? "—"} · costo prospectivo perfil{" "}
                  {usd(selectedRun.metrics?.cost_prospective_usd ?? 0)}
                </p>
              </div>
            )}
            <p className="text-[11px] text-slate-500">
              Prospectivo de laboratorio (ASSUMPTION de tarifas). Neto ≤ 0 no justifica cambio operativo.
            </p>
          </div>
        )}
      </div>
    </Panel>
    </div>
  );
}
