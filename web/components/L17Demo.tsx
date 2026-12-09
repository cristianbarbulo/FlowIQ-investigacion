"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type CaseInfo = {
  id: string;
  title: string;
  kind: string;
  message: string;
  shift_h: number;
  blurb: string;
  pad: string;
  expect_abstain?: boolean;
};

type EngineRun = {
  policy: string;
  solver_calls: number;
  last_solver_status: string;
  stages_done: number;
  set_idle_h: number;
  cost_with_pending_usd: number;
  elapsed_s: number;
  engine?: { simulator?: string; optimizer?: string; sand_per_stage_t?: number };
};

type L17DemoPayload = {
  case?: { id: string; title: string; kind: string; blurb: string };
  persona: { name: string; role: string; context: string };
  trigger: { set_id: string; pad: string; shift_h: number; raw: string; parser: string };
  calibration: {
    arena_tn_per_stage_p50: number;
    stages_per_day: number;
    truck_capacity_t: number;
    travel_h_planned: number;
    travel_h_observed: number;
    travel_h_observed_lo?: number;
    travel_h_observed_hi?: number;
    travel_source?: string;
    source: string;
  };
  sources_used?: Array<{
    id: string;
    label: string;
    field: string;
    value: string | number;
    classification: string;
    in_engine: boolean;
  }>;
  impact: {
    trucks_out_of_window: number;
    cost_do_nothing_usd: number;
    lanes: Array<{
      id: string;
      label: string;
      old_window?: string;
      new_window?: string;
      problem?: string;
      status: string;
    }>;
  };
  options: {
    historical: {
      id: string;
      title: string;
      summary: string;
      actions: string[];
      metrics: Record<string, number>;
      show: boolean;
    };
    system: {
      id: string;
      title: string;
      summary: string;
      actions: string[];
      metrics: Record<string, number | string>;
      show: boolean;
      abstain?: boolean;
    };
  };
  recommended_option_id: string;
  decision: { actor: string; rule: string };
  messages_if_apply: Array<{ to: string; body: string }>;
  honesty: { real_public: string; reference?: string; simulated: string; not_included: string };
  engine?: {
    passes: {
      noop_no_policy: EngineRun;
      historical: EngineRun;
      system_ortools: EngineRun;
    };
    pipeline: string[];
  };
  cases_available?: CaseInfo[];
};

const DEFAULT_MSG = "el set 3 arranca el jueves, el PAD no está liberado";

function Tag({
  children,
  tone = "slate",
}: {
  children: React.ReactNode;
  tone?: "slate" | "amber" | "emerald" | "red" | "sky";
}) {
  const cls =
    tone === "amber"
      ? "border-amber-500/40 bg-amber-500/10 text-amber-200"
      : tone === "emerald"
        ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
        : tone === "red"
          ? "border-red-500/40 bg-red-500/10 text-red-200"
          : tone === "sky"
            ? "border-sky-500/40 bg-sky-500/10 text-sky-200"
            : "border-slate-600 bg-slate-800 text-slate-300";
  return (
    <span className={`rounded-md border px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide ${cls}`}>
      {children}
    </span>
  );
}

function usd(n: number) {
  return n.toLocaleString("es-AR", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-2">
      <div className="text-[10px] uppercase tracking-wider text-slate-500">{label}</div>
      <div className="mt-0.5 text-[14px] font-semibold tabular-nums text-slate-100">{value}</div>
    </div>
  );
}

export default function L17Demo() {
  const [msg, setMsg] = useState(DEFAULT_MSG);
  const [caseId, setCaseId] = useState<string>("c1_pad_no_liberado");
  const [cases, setCases] = useState<CaseInfo[]>([]);
  const [data, setData] = useState<L17DemoPayload | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [applied, setApplied] = useState<string | null>(null);
  const [chosen, setChosen] = useState<string | null>(null);

  const run = useCallback(async (text: string, id?: string) => {
    setBusy(true);
    setErr(null);
    setApplied(null);
    try {
      const res = await fetch(`${API_URL}/api/l17/demo`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ message: text, case_id: id || undefined }),
      });
      if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
      const body = (await res.json()) as L17DemoPayload;
      setData(body);
      setChosen(body.recommended_option_id);
      if (body.cases_available?.length) setCases(body.cases_available);
      if (body.case?.id) setCaseId(body.case.id);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
      setData(null);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    void run(DEFAULT_MSG, "c1_pad_no_liberado");
  }, [run]);

  const optA = data?.options.historical;
  const optB = data?.options.system;
  const eng = data?.engine?.passes.system_ortools;
  const proposalSand =
    chosen === "B_sistema" && optB?.show
      ? `propuesta: CP-SAT ${eng?.solver_calls ?? "?"} calls`
      : optA
        ? "propuesta: hold / reponer tarde"
        : "";
  const proposalCrew = "turno B";

  return (
    <div className="space-y-4" data-testid="l17-demo">
      <Panel>
        <PanelHeader
          title={`${data?.persona.name ?? "Laura"} · ${data?.persona.role ?? "Coordinadora de arena"}`}
          sub={data?.persona.context ?? "Set 3 · PAD B · martes 02:10"}
        />
        <div className="flex flex-wrap gap-2 px-4 pb-2">
          <Tag tone="emerald">REAL_PUBLIC · Adjunto IV</Tag>
          <Tag tone="sky">REFERENCE · 48→70/75 h Entre Ríos</Tag>
          <Tag tone="amber">SIMULATED · programa / flota / cuadrilla</Tag>
          <Tag>ASSUMPTION · USD/h</Tag>
          {eng ? (
            <Tag tone="sky">
              OR-Tools {eng.last_solver_status} · {eng.solver_calls} calls
            </Tag>
          ) : null}
        </div>

        <div className="px-4 pb-3">
          <div className="mb-1.5 text-[10.5px] uppercase tracking-wider text-slate-500">
            Casos concretos (5)
          </div>
          <div className="flex flex-wrap gap-1.5" data-testid="l17-cases">
            {(cases.length ? cases : [{ id: "c1_pad_no_liberado", title: "PAD no liberado · +14 h", message: DEFAULT_MSG } as CaseInfo]).map(
              (c) => (
                <button
                  key={c.id}
                  type="button"
                  data-testid={`l17-case-${c.id}`}
                  disabled={busy}
                  onClick={() => {
                    setMsg(c.message);
                    setCaseId(c.id);
                    void run(c.message, c.id);
                  }}
                  className={`rounded-lg border px-2.5 py-1.5 text-left text-[11px] transition ${
                    caseId === c.id
                      ? "border-sky-500/60 bg-sky-500/15 text-sky-100"
                      : "border-slate-700 text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  <div className="font-medium">{c.title}</div>
                </button>
              ),
            )}
          </div>
          {data?.case?.blurb ? (
            <p className="mt-2 text-[11px] text-slate-500">{data.case.blurb}</p>
          ) : null}
        </div>

        <div className="space-y-3 px-4 pb-4">
          <label className="block text-[12px]">
            <span className="mb-1 block text-[10.5px] uppercase tracking-wider text-slate-500">
              1 · El aviso (WhatsApp / planilla)
            </span>
            <textarea
              data-testid="l17-message"
              value={msg}
              onChange={(e) => setMsg(e.target.value)}
              rows={2}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-[13px] text-slate-100 placeholder:text-slate-600 focus:border-sky-500/60 focus:outline-none"
            />
          </label>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              data-testid="l17-run"
              disabled={busy}
              onClick={() => void run(msg, caseId)}
              className="rounded-lg bg-sky-500 px-3 py-2 text-[12px] font-semibold text-slate-950 hover:bg-sky-400 disabled:opacity-60"
            >
              {busy ? "SimPy + OR-Tools…" : "Aplicar cambio de programa"}
            </button>
            <button
              type="button"
              data-testid="l17-preset"
              disabled={busy}
              onClick={() => {
                setMsg(DEFAULT_MSG);
                setCaseId("c1_pad_no_liberado");
                void run(DEFAULT_MSG, "c1_pad_no_liberado");
              }}
              className="rounded-lg border border-slate-700 px-3 py-2 text-[12px] text-slate-300 hover:bg-slate-800"
            >
              Caso demo +14 h
            </button>
          </div>
          {err ? <ErrorNote message={err} /> : null}
        </div>
      </Panel>

      {!data || busy ? (
        <Panel className="items-center justify-center py-10">
          <span className="flex items-center gap-2 text-[12px] text-slate-400">
            <Spinner /> Pasada real: Adjunto IV → SimPy → CP-SAT…
          </span>
        </Panel>
      ) : (
        <>
          <Panel>
            <PanelHeader
              title="2 · Impacto en la línea de tiempo"
              sub="Rojo = fuera de ventana · verde = propuesta · el set parado cuesta"
            />
            <div className="space-y-3 px-4 pb-4">
              <div className="grid grid-cols-4 gap-1 text-[10px] uppercase tracking-wider text-slate-500">
                <span>Carril</span>
                <span className="col-span-3 flex justify-between px-1">
                  <span>Mar</span>
                  <span>Mié</span>
                  <span>Jue</span>
                  <span>Vie</span>
                </span>
              </div>

              {data.impact.lanes.map((lane) => (
                <div key={lane.id} data-testid={`l17-lane-${lane.id}`} className="space-y-1.5">
                  <div className="text-[12px] font-medium text-slate-200">{lane.label}</div>
                  <div className="relative h-9 overflow-hidden rounded-lg border border-slate-800 bg-slate-950">
                    {lane.id === "set" ? (
                      <>
                        <div className="absolute left-[8%] top-1.5 h-6 w-[28%] rounded bg-slate-700/90" title="ventana vieja" />
                        <div className="absolute left-[42%] top-1.5 h-6 w-[40%] rounded bg-sky-500/70" title="ventana nueva" />
                      </>
                    ) : (
                      <>
                        <div
                          className={`absolute left-[12%] top-1.5 h-6 rounded px-2 text-[10px] font-medium leading-6 text-white ${
                            lane.status === "red" ? "w-[46%] bg-red-500/80" : "w-[40%] bg-slate-600"
                          }`}
                        >
                          {lane.problem}
                        </div>
                        <div className="absolute left-[60%] top-1.5 h-6 w-[32%] rounded bg-emerald-500/75 px-2 text-[10px] font-medium leading-6 text-emerald-50">
                          {lane.id === "sand" ? proposalSand : proposalCrew}
                        </div>
                      </>
                    )}
                  </div>
                  {lane.id === "set" ? (
                    <p className="text-[11px] text-slate-500">
                      {lane.old_window} → {lane.new_window}
                    </p>
                  ) : null}
                </div>
              ))}

              <div className="grid gap-2 sm:grid-cols-3">
                <Metric label="Si no actúa" value={usd(data.impact.cost_do_nothing_usd)} />
                <Metric label="Camiones fuera" value={String(data.impact.trucks_out_of_window)} />
                <Metric
                  label="Arena/etapa p50"
                  value={`${data.calibration.arena_tn_per_stage_p50.toFixed(0)} t`}
                />
              </div>
              <p className="text-[11px] text-slate-500">
                {data.calibration.source} · viaje{" "}
                {data.calibration.travel_h_planned}→
                {data.calibration.travel_h_observed_lo ?? 70}/
                {data.calibration.travel_h_observed_hi ?? 75} h (
                {data.calibration.travel_source ?? "Evento / Planeta Camión · Entre Ríos"}) · camión{" "}
                {data.calibration.truck_capacity_t} t
              </p>
            </div>
          </Panel>

          <div className="grid gap-4 md:grid-cols-2">
            <Panel data-testid="l17-option-a" className={chosen === "A_historico" ? "ring-1 ring-sky-500/50" : ""}>
              <PanelHeader title="A · Mejor histórico" sub={optA?.summary} />
              <ul className="space-y-1.5 px-4 text-[12px] text-slate-300">
                {optA?.actions.map((a) => (
                  <li key={a} className="flex gap-2">
                    <span className="text-sky-400">·</span>
                    <span>{a}</span>
                  </li>
                ))}
              </ul>
              <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-800 px-4 py-3">
                <Metric label="Costo" value={usd(Number(optA?.metrics.cost_usd ?? 0))} />
                <Metric label="Ahorro vs no actuar" value={usd(Number(optA?.metrics.saving_vs_noop_usd ?? 0))} />
              </div>
              <div className="px-4 pb-4">
                <button
                  type="button"
                  className={`w-full rounded-lg px-3 py-2.5 text-[12px] font-semibold ${
                    chosen === "A_historico"
                      ? "bg-sky-500 text-slate-950"
                      : "border border-slate-700 text-slate-200 hover:bg-slate-800"
                  }`}
                  onClick={() => setChosen("A_historico")}
                >
                  Elegir A
                </button>
              </div>
            </Panel>

            <Panel data-testid="l17-option-b" className={chosen === "B_sistema" ? "ring-1 ring-emerald-500/50" : ""}>
              <PanelHeader
                title="B · Mejor del sistema"
                sub={optB?.show ? String(optB.summary) : "Abstención: no mejora al histórico / no actuar"}
              />
              {optB?.show ? (
                <>
                  <ul className="space-y-1.5 px-4 text-[12px] text-slate-300">
                    {optB.actions.map((a) => (
                      <li key={a} className="flex gap-2">
                        <span className="text-emerald-400">·</span>
                        <span>{a}</span>
                      </li>
                    ))}
                  </ul>
                  <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-800 px-4 py-3">
                    <Metric label="Costo" value={usd(Number(optB.metrics.cost_usd))} />
                    <Metric
                      label="Ahorro vs histórico"
                      value={usd(Number(optB.metrics.saving_vs_historico_usd))}
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-2 px-4 pb-2">
                    <Metric label="Solver calls" value={String(optB.metrics.solver_calls)} />
                    <Metric label="Status" value={String(optB.metrics.solver_status ?? "—")} />
                  </div>
                  <div className="px-4 pb-4">
                    <button
                      type="button"
                      className={`w-full rounded-lg px-3 py-2.5 text-[12px] font-semibold ${
                        chosen === "B_sistema"
                          ? "bg-emerald-500 text-slate-950"
                          : "border border-slate-700 text-slate-200 hover:bg-slate-800"
                      }`}
                      onClick={() => setChosen("B_sistema")}
                    >
                      Elegir B
                    </button>
                  </div>
                </>
              ) : (
                <div className="px-4 pb-4 text-[12px] text-slate-400">
                  <Tag tone="amber">No recomienda</Tag>
                  <p className="mt-2">{optB?.summary}</p>
                  {eng ? (
                    <p className="mt-2 text-[11px] text-slate-500">
                      Motor sí corrió: {eng.solver_calls} calls CP-SAT ({eng.last_solver_status}) — abstención por
                      costo, no por fallo.
                    </p>
                  ) : null}
                </div>
              )}
            </Panel>
          </div>

          <Panel data-testid="l17-engine">
            <PanelHeader
              title="3 · Evidencia de motor (esta pasada)"
              sub="Misma física SimPy + Adjunto IV; cambia solo la política"
            />
            <div className="grid gap-2 px-4 pb-3 sm:grid-cols-3">
              <Metric
                label="No actuar (freeze)"
                value={`${usd(data.engine?.passes.noop_no_policy.cost_with_pending_usd ?? 0)} · ${data.engine?.passes.noop_no_policy.stages_done ?? 0} et.`}
              />
              <Metric
                label="A histórico"
                value={`${usd(data.engine?.passes.historical.cost_with_pending_usd ?? 0)} · ${data.engine?.passes.historical.policy ?? ""}`}
              />
              <Metric
                label="B OR-Tools"
                value={`${eng?.solver_calls ?? 0}× ${eng?.last_solver_status ?? "—"} · ${eng?.elapsed_s ?? "?"}s`}
              />
            </div>
            <ol className="space-y-1 px-4 pb-4 text-[11px] text-slate-400">
              {(data.engine?.pipeline ?? []).map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          </Panel>

          <Panel>
            <PanelHeader title="4 · Decide Laura" sub={data.decision.rule} />
            <div className="flex flex-wrap items-center gap-2 px-4 pb-4">
              <button
                type="button"
                data-testid="l17-apply"
                disabled={!chosen}
                onClick={() => setApplied(chosen)}
                className="rounded-lg bg-emerald-500 px-3 py-2.5 text-[12px] font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
              >
                Aplicar y avisar
              </button>
              <Tag tone="sky">Recomendado: {data.recommended_option_id}</Tag>
            </div>
            {applied ? (
              <div className="space-y-2 border-t border-slate-800 px-4 py-3" data-testid="l17-messages">
                <p className="text-[12px] font-medium text-slate-200">Avisos listos (no despacha solo):</p>
                {data.messages_if_apply.map((m) => (
                  <div key={m.to} className="rounded-lg border border-slate-800 bg-slate-950/70 px-3 py-2 text-[12px]">
                    <div className="font-semibold text-slate-100">Para: {m.to}</div>
                    <div className="mt-1 text-slate-400">{m.body}</div>
                  </div>
                ))}
              </div>
            ) : null}
          </Panel>

          <p className="px-1 text-[11px] text-slate-500">
            Honestidad: {data.honesty.real_public}. Referencia:{" "}
            {data.honesty.reference ?? "48→70/75 h Entre Ríos"}. Simulado: {data.honesty.simulated}.
            Fuera: {data.honesty.not_included}.
          </p>
        </>
      )}
    </div>
  );
}
