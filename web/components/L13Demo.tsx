"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type CaseInfo = { id: string; title: string; blurb: string };

type Assignment = {
  from_pad: string;
  to: string;
  to_type: string;
  to_label?: string;
  volume_m3: number;
  distance_km: number;
  frac_en_dias?: number;
  blend_pct_on_demand?: number;
  why: string;
  costs: {
    total_spend_usd: number;
    canon_saved_usd?: number;
    net_usd?: number;
    haul_usd?: number;
    treat_usd?: number;
    disposal_usd?: number;
  };
};

type Pad = {
  id: string;
  yacimiento: string;
  flowback_disponible_m3: number;
  demanda_proxima_m3: number;
  frac_en_dias: number;
  agua_inyectada_m3: number;
  water_class?: string;
  coords_class?: string;
};

type DemoPayload = {
  case?: CaseInfo;
  cases_available?: CaseInfo[];
  persona: { name: string; role: string; context: string };
  pads: Pad[];
  disposals: Array<{ id: string; label: string }>;
  kpi: {
    available_m3: number;
    reused_m3: number;
    disposed_m3: number;
    reuse_pct: number;
    target_reuse_pct: number;
    meets_pilot_10pct: boolean;
    plan_spend_usd: number;
    baseline_all_dispose_usd: number;
    canon_saved_usd: number;
    improvement_vs_all_dispose_usd: number;
  };
  plan_view?: { assignments: Assignment[] };
  plan?: { assignments: Assignment[] };
  steps: Array<{ step: number; title: string; payload: Record<string, unknown> }>;
  bundle_meta?: { honesty: Record<string, string>; regulation: Record<string, unknown> };
  decision_rule: string;
};

function usd(n: number) {
  return n.toLocaleString("es-AR", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
}

export default function L13Demo() {
  const [caseId, setCaseId] = useState("c1_balance_10");
  const [data, setData] = useState<DemoPayload | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const [regOk, setRegOk] = useState<string | null>(null);
  const [regBusy, setRegBusy] = useState(false);

  const run = useCallback(async (id: string) => {
    setBusy(true);
    setErr(null);
    setRegOk(null);
    try {
      const res = await fetch(`${API_URL}/api/l13/demo`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ case_id: id }),
      });
      if (!res.ok) throw new Error(`${res.status}`);
      setData((await res.json()) as DemoPayload);
      setCaseId(id);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
      setData(null);
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    void run("c1_balance_10");
  }, [run]);

  const assigns = data?.plan_view?.assignments || data?.plan?.assignments || [];
  const cases = data?.cases_available || [];

  const register = async (accepted: boolean) => {
    setRegBusy(true);
    setRegOk(null);
    try {
      const res = await fetch(`${API_URL}/api/l13/register`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          case_id: caseId,
          accepted,
          operator_note: note || (accepted ? "Plan aceptado" : "Plan corregido / anotado"),
          assignments: assigns,
        }),
      });
      if (!res.ok) throw new Error(`${res.status}`);
      const body = (await res.json()) as { id?: string; ficha?: { titulo?: string; record_id?: string } };
      setRegOk(
        `${body.ficha?.titulo || "Registro OK"} · id ${body.id?.slice(0, 8) || "—"}… (trazabilidad demo)`,
      );
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setRegBusy(false);
    }
  };

  return (
    <div className="space-y-4" data-testid="l13-demo">
      <Panel>
        <PanelHeader
          title={`${data?.persona.name ?? "Mariano"} · ${data?.persona.role ?? "Ingeniero de agua"}`}
          sub={data?.persona.context}
        />
        <div className="space-y-3 px-4 pb-4">
          <div className="flex flex-wrap gap-2 text-[10px] font-medium uppercase tracking-wide">
            <span className="rounded-md border border-emerald-500/40 bg-emerald-500/10 px-1.5 py-0.5 text-emerald-200">
              L13 · reúso flowback
            </span>
            <span className="rounded-md border border-emerald-500/40 bg-emerald-500/10 px-1.5 py-0.5 text-emerald-200">
              Adjunto IV · REAL_PUBLIC
            </span>
            <span className="rounded-md border border-amber-500/40 bg-amber-500/10 px-1.5 py-0.5 text-amber-200">
              Coords / lotes · SIMULATED+ASSUMPTION
            </span>
            <span className="rounded-md border border-sky-500/40 bg-sky-500/10 px-1.5 py-0.5 text-sky-200">
              Meta piloto ≥10%
            </span>
          </div>

          <div>
            <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Escenarios L13
            </div>
            <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3" data-testid="l13-cases">
              {cases.map((c, idx) => (
                <button
                  key={c.id}
                  type="button"
                  data-testid={`l13-case-${c.id}`}
                  disabled={busy}
                  onClick={() => void run(c.id)}
                  className={`rounded-xl border px-3 py-2.5 text-left text-[12px] transition ${
                    caseId === c.id
                      ? "border-emerald-400/70 bg-emerald-500/15 text-emerald-50"
                      : "border-slate-700 bg-slate-950/50 text-slate-200 hover:bg-slate-800"
                  }`}
                >
                  <span className="mr-2 inline-flex h-5 w-5 items-center justify-center rounded-full bg-slate-800 text-[10px] font-bold">
                    {idx + 1}
                  </span>
                  <span className="font-semibold">{c.title}</span>
                </button>
              ))}
            </div>
            {data?.case?.blurb ? (
              <p className="mt-2 text-[12px] text-slate-400">{data.case.blurb}</p>
            ) : null}
          </div>

          <button
            type="button"
            data-testid="l13-propose"
            disabled={busy}
            onClick={() => void run(caseId)}
            className="rounded-lg bg-emerald-500 px-3 py-2 text-[12px] font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
          >
            {busy ? "Calculando destinos…" : "Proponer destinos de cada lote"}
          </button>
          {err ? <ErrorNote message={err} /> : null}
        </div>
      </Panel>

      {!data || busy ? (
        <Panel className="items-center justify-center py-10">
          <span className="flex items-center gap-2 text-[12px] text-slate-400">
            <Spinner /> Pads + distancias + costos ASSUMPTION…
          </span>
        </Panel>
      ) : (
        <>
          <div className="grid gap-3 sm:grid-cols-4" data-testid="l13-kpi">
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-emerald-300/80">Reúso del lote</div>
              <div className="tnum text-[22px] font-semibold text-white">{data.kpi.reuse_pct}%</div>
              <div className="text-[11px] text-slate-400">meta {data.kpi.target_reuse_pct}%</div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">Reusado</div>
              <div className="tnum text-[18px] font-semibold text-white">
                {data.kpi.reused_m3.toLocaleString("es-AR")} m³
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">A sumidero</div>
              <div className="tnum text-[18px] font-semibold text-white">
                {data.kpi.disposed_m3.toLocaleString("es-AR")} m³
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">Piloto ≥10%</div>
              <div className="text-[18px] font-semibold text-white">
                {data.kpi.meets_pilot_10pct ? "CUMPLE" : "NO"}
              </div>
            </div>
          </div>

          <Panel data-testid="l13-pads">
            <PanelHeader title="Pads · flowback disponible y fractura próxima" sub="Agua pozo REAL_PUBLIC · lote/coords demo" />
            <div className="divide-y divide-slate-800">
              {data.pads.map((p) => (
                <div key={p.id} className="flex flex-wrap items-baseline justify-between gap-2 px-4 py-2.5 text-[12.5px]">
                  <div>
                    <span className="font-semibold text-white">{p.id}</span>
                    <span className="ml-2 text-slate-400">{p.yacimiento}</span>
                  </div>
                  <div className="tnum text-slate-300">
                    lote {p.flowback_disponible_m3.toLocaleString("es-AR")} m³ · demanda{" "}
                    {p.demanda_proxima_m3.toLocaleString("es-AR")} m³ · frac en {p.frac_en_dias} d
                  </div>
                </div>
              ))}
            </div>
          </Panel>

          <Panel data-testid="l13-assignments">
            <PanelHeader title="Propuesta · destino de cada lote" sub="Reúso cercano vs sumidero · costos ASSUMPTION/REFERENCE" />
            <div className="divide-y divide-slate-800">
              {assigns.map((a, i) => (
                <div key={`${a.from_pad}-${a.to}-${i}`} className="px-4 py-3 text-[12.5px]">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-semibold text-white">
                      {a.from_pad} → {a.to_type === "disposal" ? a.to_label || a.to : a.to}
                    </span>
                    <span
                      className={`rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase ${
                        a.to_type === "reuse_pad"
                          ? "bg-emerald-500/20 text-emerald-200"
                          : "bg-amber-500/20 text-amber-200"
                      }`}
                    >
                      {a.to_type === "reuse_pad" ? "reúso" : "sumidero"}
                    </span>
                    <span className="tnum text-slate-400">
                      {a.volume_m3.toLocaleString("es-AR")} m³ · {a.distance_km} km
                    </span>
                  </div>
                  <p className="mt-1 text-slate-400">{a.why}</p>
                  <p className="mt-1 tnum text-[11px] text-slate-500">
                    gasto {usd(a.costs.total_spend_usd)}
                    {a.costs.canon_saved_usd
                      ? ` · canon evitado ${usd(a.costs.canon_saved_usd)}`
                      : ""}
                  </p>
                </div>
              ))}
            </div>
            <div className="border-t border-slate-800 px-4 py-3 text-[12px] text-slate-300">
              Vs tirar todo a sumidero: plan {usd(data.kpi.plan_spend_usd)} · baseline{" "}
              {usd(data.kpi.baseline_all_dispose_usd)} · canon evitado {usd(data.kpi.canon_saved_usd)}
            </div>
          </Panel>

          <Panel data-testid="l13-register">
            <PanelHeader
              title="5 · Registro / trazabilidad"
              sub="El operador acepta o corrige — queda la ficha (Disp. 260/26 · canon)"
            />
            <div className="space-y-3 px-4 pb-4">
              <p className="text-[12.5px] text-slate-300">{data.decision_rule}</p>
              <textarea
                data-testid="l13-note"
                value={note}
                onChange={(e) => setNote(e.target.value)}
                rows={2}
                placeholder="Nota del operador (opcional)…"
                className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-[13px] text-slate-100"
              />
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  data-testid="l13-accept"
                  disabled={regBusy}
                  onClick={() => void register(true)}
                  className="rounded-lg bg-emerald-500 px-3 py-2 text-[12px] font-semibold text-slate-950 disabled:opacity-50"
                >
                  Aceptar y registrar
                </button>
                <button
                  type="button"
                  data-testid="l13-correct"
                  disabled={regBusy}
                  onClick={() => void register(false)}
                  className="rounded-lg border border-slate-600 px-3 py-2 text-[12px] text-slate-200 disabled:opacity-50"
                >
                  Anotar corrección / registrar igual
                </button>
              </div>
              {regOk ? (
                <p data-testid="l13-reg-ok" className="text-[12px] text-emerald-300">
                  {regOk}
                </p>
              ) : null}
              <p className="text-[11px] text-slate-500">
                Cambio de turno: el próximo operador abre este registro y ve qué se hizo y por qué. Eso es la curva
                de aprendizaje — y la trazabilidad que la provincia pide.
              </p>
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
