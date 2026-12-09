"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type L17DemoPayload = {
  persona: { name: string; role: string; context: string };
  trigger: { set_id: string; pad: string; shift_h: number; raw: string; parser: string };
  calibration: {
    arena_tn_per_stage_p50: number;
    stages_per_day: number;
    truck_capacity_t: number;
    travel_h_planned: number;
    travel_h_observed: number;
    source: string;
  };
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
      metrics: Record<string, number>;
      show: boolean;
      abstain?: boolean;
    };
  };
  recommended_option_id: string;
  decision: { actor: string; rule: string };
  messages_if_apply: Array<{ to: string; body: string }>;
  honesty: { real_public: string; simulated: string; not_included: string };
};

const DEFAULT_MSG = "el set 3 arranca el jueves, el PAD no está liberado";

function Tag({ children, tone = "slate" }: { children: React.ReactNode; tone?: "slate" | "amber" | "emerald" | "red" }) {
  const cls =
    tone === "amber"
      ? "border-amber-300 bg-amber-50 text-amber-900"
      : tone === "emerald"
        ? "border-emerald-300 bg-emerald-50 text-emerald-900"
        : tone === "red"
          ? "border-red-300 bg-red-50 text-red-900"
          : "border-slate-300 bg-slate-50 text-slate-700";
  return <span className={`rounded border px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide ${cls}`}>{children}</span>;
}

function usd(n: number) {
  return n.toLocaleString("es-AR", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
}

export default function L17Demo() {
  const [msg, setMsg] = useState(DEFAULT_MSG);
  const [data, setData] = useState<L17DemoPayload | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [applied, setApplied] = useState<string | null>(null);
  const [chosen, setChosen] = useState<string | null>(null);

  const run = useCallback(async (text: string) => {
    setBusy(true);
    setErr(null);
    setApplied(null);
    try {
      const res = await fetch(`${API_URL}/api/l17/demo`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ message: text }),
      });
      if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
      const body = (await res.json()) as L17DemoPayload;
      setData(body);
      setChosen(body.recommended_option_id);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
      setData(null);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    void run(DEFAULT_MSG);
  }, [run]);

  const optA = data?.options.historical;
  const optB = data?.options.system;

  return (
    <div className="space-y-4" data-testid="l17-demo">
      <Panel>
        <PanelHeader
          title={`${data?.persona.name ?? "Laura"} · ${data?.persona.role ?? "Coordinadora de arena"}`}
          sub={data?.persona.context ?? "Set 3 · PAD B"}
        />
        <div className="flex flex-wrap gap-2 px-4 pb-2">
          <Tag tone="emerald">REAL_PUBLIC · Adjunto IV</Tag>
          <Tag tone="amber">SIMULATED · programa / camiones / cuadrilla</Tag>
          <Tag>ASSUMPTION · USD/h</Tag>
        </div>
        <div className="space-y-3 px-4 pb-4">
          <label className="block text-[12px]">
            <span className="mb-1 block text-[10.5px] uppercase tracking-wider text-slate-500">1 · El aviso (WhatsApp / planilla)</span>
            <textarea
              data-testid="l17-message"
              value={msg}
              onChange={(e) => setMsg(e.target.value)}
              rows={2}
              className="w-full rounded border border-slate-300 px-3 py-2 text-[13px] focus:border-petrol-700 focus:outline-none"
            />
          </label>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              data-testid="l17-run"
              disabled={busy}
              onClick={() => void run(msg)}
              className="rounded bg-petrol-900 px-3 py-2 text-[12px] font-semibold text-white hover:bg-petrol-800 disabled:opacity-60"
            >
              {busy ? "Recalculando…" : "Aplicar cambio de programa"}
            </button>
            <button
              type="button"
              data-testid="l17-preset"
              disabled={busy}
              onClick={() => {
                setMsg(DEFAULT_MSG);
                void run(DEFAULT_MSG);
              }}
              className="rounded border border-slate-300 px-3 py-2 text-[12px] text-slate-700 hover:bg-slate-50"
            >
              Caso demo +14 h
            </button>
          </div>
          {err ? <ErrorNote message={err} /> : null}
        </div>
      </Panel>

      {!data || busy ? (
        <Panel className="items-center justify-center py-10">
          <span className="flex items-center gap-2 text-[12px] text-slate-500">
            <Spinner /> Cargando demo L17…
          </span>
        </Panel>
      ) : (
        <>
          <Panel>
            <PanelHeader title="2 · Impacto" sub="Rojo = fuera de ventana · el set parado cuesta, no ahorra" />
            <div className="space-y-2 px-4 pb-4">
              {data.impact.lanes.map((lane) => (
                <div
                  key={lane.id}
                  data-testid={`l17-lane-${lane.id}`}
                  className={`rounded border px-3 py-2 ${
                    lane.status === "red" ? "border-red-300 bg-red-50" : "border-slate-200 bg-white"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-[13px] font-semibold text-slate-900">{lane.label}</span>
                    {lane.status === "red" ? <Tag tone="red">Fuera de ventana</Tag> : <Tag>Corrido</Tag>}
                  </div>
                  <p className="mt-1 text-[12px] text-slate-600">
                    {lane.problem || `${lane.old_window ?? ""} → ${lane.new_window ?? ""}`}
                  </p>
                </div>
              ))}
              <p className="text-[12px] text-slate-600">
                Si no actúa: <strong>{usd(data.impact.cost_do_nothing_usd)}</strong> de espera/riesgo ·{" "}
                {data.impact.trucks_out_of_window} camiones desalineados
              </p>
              <p className="text-[11px] text-slate-500">
                Calibración arena/etapa p50 = {data.calibration.arena_tn_per_stage_p50.toFixed(1)} t ({data.calibration.source}) ·
                viaje ref. {data.calibration.travel_h_planned}→{data.calibration.travel_h_observed} h
              </p>
            </div>
          </Panel>

          <div className="grid gap-4 md:grid-cols-2">
            <Panel data-testid="l17-option-a">
              <PanelHeader title="A · Mejor histórico" sub={optA?.summary} />
              <ul className="space-y-1 px-4 text-[12px] text-slate-700">
                {optA?.actions.map((a) => (
                  <li key={a}>· {a}</li>
                ))}
              </ul>
              <div className="mt-3 space-y-1 border-t border-slate-100 px-4 py-3 text-[12px]">
                <div>
                  Costo: <strong>{usd(optA?.metrics.cost_usd ?? 0)}</strong>
                </div>
                <div>
                  Ahorro vs no actuar: <strong>{usd(optA?.metrics.saving_vs_noop_usd ?? 0)}</strong>
                </div>
                <div>
                  Camiones fuera después: <strong>{optA?.metrics.trucks_out_of_window_after}</strong>
                </div>
              </div>
              <div className="px-4 pb-4">
                <button
                  type="button"
                  className={`w-full rounded px-3 py-2 text-[12px] font-semibold ${
                    chosen === "A_historico" ? "bg-petrol-900 text-white" : "border border-slate-300 text-slate-700"
                  }`}
                  onClick={() => setChosen("A_historico")}
                >
                  Elegir A
                </button>
              </div>
            </Panel>

            <Panel data-testid="l17-option-b">
              <PanelHeader
                title="B · Mejor del sistema"
                sub={optB?.show ? optB.summary : "Abstención: no mejora al histórico / no actuar"}
              />
              {optB?.show ? (
                <>
                  <ul className="space-y-1 px-4 text-[12px] text-slate-700">
                    {optB.actions.map((a) => (
                      <li key={a}>· {a}</li>
                    ))}
                  </ul>
                  <div className="mt-3 space-y-1 border-t border-slate-100 px-4 py-3 text-[12px]">
                    <div>
                      Costo: <strong>{usd(optB.metrics.cost_usd)}</strong>
                    </div>
                    <div>
                      Ahorro vs histórico: <strong>{usd(optB.metrics.saving_vs_historico_usd)}</strong>
                    </div>
                    <div>
                      Camiones fuera después: <strong>{optB.metrics.trucks_out_of_window_after}</strong>
                    </div>
                  </div>
                  <div className="px-4 pb-4">
                    <button
                      type="button"
                      className={`w-full rounded px-3 py-2 text-[12px] font-semibold ${
                        chosen === "B_sistema" ? "bg-petrol-900 text-white" : "border border-slate-300 text-slate-700"
                      }`}
                      onClick={() => setChosen("B_sistema")}
                    >
                      Elegir B
                    </button>
                  </div>
                </>
              ) : (
                <div className="px-4 pb-4 text-[12px] text-slate-600">
                  <Tag tone="amber">No recomienda</Tag>
                  <p className="mt-2">{optB?.summary}</p>
                </div>
              )}
            </Panel>
          </div>

          <Panel>
            <PanelHeader title="4 · Decide Laura" sub={data.decision.rule} />
            <div className="flex flex-wrap gap-2 px-4 pb-4">
              <button
                type="button"
                data-testid="l17-apply"
                disabled={!chosen}
                onClick={() => setApplied(chosen)}
                className="rounded bg-emerald-700 px-3 py-2 text-[12px] font-semibold text-white hover:bg-emerald-600 disabled:opacity-50"
              >
                Aplicar y avisar
              </button>
              <span className="self-center text-[11px] text-slate-500">
                Recomendado por FlowIQ: <strong>{data.recommended_option_id}</strong>
              </span>
            </div>
            {applied ? (
              <div className="space-y-2 border-t border-slate-100 px-4 py-3" data-testid="l17-messages">
                <p className="text-[12px] font-medium text-slate-800">Avisos listos (no despacha solo):</p>
                {data.messages_if_apply.map((m) => (
                  <div key={m.to} className="rounded border border-slate-200 bg-slate-50 px-3 py-2 text-[12px]">
                    <div className="font-semibold text-slate-800">Para: {m.to}</div>
                    <div className="mt-1 text-slate-600">{m.body}</div>
                  </div>
                ))}
              </div>
            ) : null}
          </Panel>

          <p className="px-1 text-[11px] text-slate-500">
            Honestidad: {data.honesty.real_public}. Simulado: {data.honesty.simulated}. Fuera: {data.honesty.not_included}.
          </p>
        </>
      )}
    </div>
  );
}
