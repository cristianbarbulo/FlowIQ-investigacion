"use client";

import { useCallback, useEffect, useState } from "react";
import { API_URL } from "@/lib/api";
import { ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type CaseInfo = { id: string; title: string; blurb: string; target_reuse_pct?: number };

type Assignment = {
  from_pad: string;
  to: string;
  to_type: string;
  to_label?: string;
  volume_m3: number;
  distance_km: number;
  costs: { total_spend_usd: number; canon_saved_usd?: number };
};

type ProposalBrief = {
  flow_trail: Array<{ n: number; title: string; line: string }>;
  history: {
    id?: string;
    summary?: string;
    blend_pct?: number;
    distance_km?: number;
    outcome?: string;
    source?: string;
  };
  improvement: {
    yes: boolean;
    label: string;
    detail: string;
    meets_pilot_10pct: boolean;
    vs_hoy_3pct_canon_extra_usd?: number;
  };
  how: string[];
  moves_reuse: Array<{
    from_pad: string;
    to: string;
    volume_m3: number;
    distance_km: number;
    frac_en_dias?: number;
    blend_pct_on_demand?: number;
    canon_saved_usd?: number;
    treat_usd?: number;
    haul_usd?: number;
    net_saving_usd?: number;
  }>;
  moves_dispose_flete?: Array<{
    from_pad: string;
    to: string;
    to_label?: string;
    volume_m3: number;
    distance_km: number;
    rejected_to: string;
    rejected_distance_km: number;
    rejected_net_usd: number;
  }>;
  dispose_summary: { n: number; volume_m3: number };
  result: {
    reuse_pct: number;
    target_reuse_pct: number;
    reused_m3: number;
    disposed_m3: number;
    canon_saved_usd: number;
    canon_usd_per_m3?: number;
    meets_pilot_10pct: boolean;
    plan_spend_usd: number;
    net_saving_usd?: number;
  };
};

type DemoPayload = {
  case?: CaseInfo;
  cases_available?: CaseInfo[];
  persona: { name: string; role: string; context: string };
  proposal_brief?: ProposalBrief;
  plan_view?: { assignments: Assignment[] };
  plan?: { assignments: Assignment[] };
  kpi?: { reuse_pct: number; meets_pilot_10pct: boolean };
  cost_context?: {
    canon_usd_per_m3_vigente?: number;
    canon_usd_per_m3_enero_2027?: number;
  };
  decision_rule: string;
};

function usd(n: number) {
  return n.toLocaleString("es-AR", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
}

export default function L13Demo() {
  const [caseId, setCaseId] = useState("c_pasar_10");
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
    void run("c_pasar_10");
  }, [run]);

  const assigns = data?.plan_view?.assignments || data?.plan?.assignments || [];
  const cases = data?.cases_available || [];
  const brief = data?.proposal_brief;
  const cost = data?.cost_context;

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
      const body = (await res.json()) as { id?: string; ficha?: { titulo?: string } };
      setRegOk(`${body.ficha?.titulo || "Registro OK"} · ${body.id?.slice(0, 8) || "—"}…`);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setRegBusy(false);
    }
  };

  return (
    <div className="space-y-4" data-testid="l13-demo">
      {/* Canon compacto */}
      <div
        data-testid="l13-canon-banner"
        className="flex flex-wrap items-center gap-x-3 gap-y-1 rounded-xl border border-amber-400/35 bg-amber-500/10 px-4 py-2.5 text-[12px] text-amber-50"
      >
        <span className="rounded bg-amber-400 px-1.5 py-0.5 text-[10px] font-bold uppercase text-slate-950">
          Canon NQN
        </span>
        <span className="tnum font-semibold text-amber-100">
          vigente {cost?.canon_usd_per_m3_vigente?.toFixed(2) ?? "4.50"}/m³
        </span>
        <span className="tnum text-red-200">ene-27 {cost?.canon_usd_per_m3_enero_2027?.toFixed(2) ?? "5.41"}/m³</span>
        <span className="text-slate-500">Dec. 792/26 · REFERENCE prensa</span>
      </div>

      <Panel>
        <PanelHeader
          title={`${data?.persona.name ?? "Mariano"} · agua`}
          sub="Elegí meta → propuesta corta → aceptar/registrar"
        />
        <div className="space-y-3 px-4 pb-4">
          <div className="grid gap-2 sm:grid-cols-3" data-testid="l13-cases">
            {cases.map((c) => (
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
                <span className="font-semibold">{c.title}</span>
              </button>
            ))}
          </div>
          <button
            type="button"
            data-testid="l13-propose"
            disabled={busy}
            onClick={() => void run(caseId)}
            className="rounded-lg bg-emerald-500 px-3 py-2 text-[12px] font-semibold text-slate-950 hover:bg-emerald-400 disabled:opacity-50"
          >
            {busy ? "Calculando…" : "Proponer"}
          </button>
          {err ? <ErrorNote message={err} /> : null}
        </div>
      </Panel>

      {!data || busy || !brief ? (
        <Panel className="items-center justify-center py-8">
          <span className="flex items-center gap-2 text-[12px] text-slate-400">
            <Spinner /> Armando propuesta…
          </span>
        </Panel>
      ) : (
        <>
          {/* Flujo que llegó a la propuesta */}
          <Panel data-testid="l13-flow-trail">
            <PanelHeader title="Flujo hasta la propuesta" sub="1 → 2 → 3 → 4" />
            <ol className="grid gap-px bg-slate-800 sm:grid-cols-4">
              {brief.flow_trail.map((s) => (
                <li key={s.n} className="bg-slate-900 px-3 py-2.5">
                  <div className="text-[10px] font-semibold uppercase tracking-wider text-emerald-400/80">
                    {s.n}. {s.title}
                  </div>
                  <p className="mt-1 text-[11.5px] leading-snug text-slate-300">{s.line}</p>
                </li>
              ))}
            </ol>
          </Panel>

          {/* Histórico + Mejora */}
          <div className="grid gap-3 sm:grid-cols-2">
            <Panel data-testid="l13-history">
              <PanelHeader title="Histórico similar" sub={brief.history.source || "REFERENCE"} />
              <div className="space-y-2 px-4 pb-4 text-[12.5px]">
                <p className="text-slate-200">
                  Blend ~{brief.history.blend_pct ?? "—"}% · {brief.history.distance_km ?? "—"} km ·{" "}
                  <span className="font-medium text-emerald-200">{brief.history.outcome || "—"}</span>
                </p>
                <p className="text-[12px] leading-snug text-slate-400">{brief.history.summary}</p>
              </div>
            </Panel>

            <div
              data-testid="l13-improvement"
              className={`rounded-xl border px-4 py-3 ${
                brief.improvement.yes
                  ? "border-emerald-500/40 bg-emerald-500/10"
                  : "border-slate-600 bg-slate-900/80"
              }`}
            >
              <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">¿Hay mejora?</div>
              <div
                className={`mt-1 text-[17px] font-semibold ${
                  brief.improvement.yes ? "text-emerald-100" : "text-slate-200"
                }`}
              >
                {brief.improvement.label}
              </div>
              <p className="mt-1 text-[12px] leading-snug text-slate-300">{brief.improvement.detail}</p>
              <div className="mt-2 text-[11px] text-slate-500">
                Piloto ≥10%:{" "}
                <span className="font-semibold text-slate-200">
                  {brief.improvement.meets_pilot_10pct ? "sí" : "no"}
                </span>
              </div>
            </div>
          </div>

          {/* Cómo + resultado */}
          <Panel data-testid="l13-assignments">
            <PanelHeader title="Cómo hacerlo" sub="Solo movimientos de reúso · sumidero resumido" />
            <div className="divide-y divide-slate-800">
              {brief.moves_reuse.map((m) => (
                <div
                  key={`${m.from_pad}-${m.to}`}
                  className="flex flex-wrap items-baseline justify-between gap-2 px-4 py-2.5 text-[12.5px]"
                >
                  <div>
                    <span className="font-semibold text-white">
                      {m.from_pad} → {m.to}
                    </span>
                    <span className="ml-2 rounded bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-emerald-200">
                      reúso
                    </span>
                  </div>
                  <div className="tnum text-slate-400">
                    {m.volume_m3.toLocaleString("es-AR")} m³ · {m.distance_km} km · frac {m.frac_en_dias} d
                    {m.net_saving_usd != null ? (
                      <span className="ml-1 font-semibold text-emerald-300">· neto +{usd(m.net_saving_usd)}</span>
                    ) : null}
                  </div>
                </div>
              ))}
              {(brief.moves_dispose_flete || []).map((m) => (
                <div
                  key={`${m.from_pad}-${m.to}-flete`}
                  className="flex flex-wrap items-baseline justify-between gap-2 px-4 py-2.5 text-[12.5px]"
                >
                  <div>
                    <span className="font-semibold text-white">
                      {m.from_pad} → {m.to_label || m.to}
                    </span>
                    <span className="ml-2 rounded bg-slate-600/40 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-200">
                      sumidero
                    </span>
                  </div>
                  <div className="tnum text-slate-400">
                    reusar en {m.rejected_to} ({m.rejected_distance_km} km) daría{" "}
                    <span className="font-semibold text-red-300">{usd(m.rejected_net_usd)}</span>: el flete se come el
                    ahorro
                  </div>
                </div>
              ))}
              <div className="px-4 py-2.5 text-[12px] text-slate-400">
                Sumidero: {brief.dispose_summary.n} remanentes ·{" "}
                {brief.dispose_summary.volume_m3.toLocaleString("es-AR")} m³ (no conviene, sin cupo o meta cubierta)
              </div>
            </div>
          </Panel>

          <div
            className="grid gap-3 rounded-xl border border-slate-700 bg-slate-900/90 p-4 sm:grid-cols-4"
            data-testid="l13-kpi"
          >
            <div>
              <div className="text-[10px] uppercase text-slate-500">Resultado reúso</div>
              <div className="tnum text-[22px] font-semibold text-white">{brief.result.reuse_pct}%</div>
              <div className="text-[11px] text-slate-400">meta {brief.result.target_reuse_pct}%</div>
            </div>
            <div>
              <div className="text-[10px] uppercase text-slate-500">Ahorro neto</div>
              <div
                className={`tnum text-[18px] font-semibold ${
                  (brief.result.net_saving_usd ?? 0) > 0 ? "text-emerald-200" : "text-red-200"
                }`}
              >
                {usd(brief.result.net_saving_usd ?? 0)}
              </div>
              <div className="text-[11px] text-slate-400">
                canon evitado {usd(brief.result.canon_saved_usd)} @ USD{" "}
                {brief.result.canon_usd_per_m3?.toFixed(2) ?? "4.50"}/m³ − tratamiento − flete
              </div>
            </div>
            <div>
              <div className="text-[10px] uppercase text-slate-500">Volumen</div>
              <div className="tnum text-[15px] font-semibold text-white">
                {brief.result.reused_m3.toLocaleString("es-AR")} m³ reuso
              </div>
              <div className="tnum text-[11px] text-slate-400">
                {brief.result.disposed_m3.toLocaleString("es-AR")} m³ sumidero
              </div>
            </div>
            <div>
              <div className="text-[10px] uppercase text-slate-500">Piloto</div>
              <div className="text-[18px] font-semibold text-white">
                {brief.result.meets_pilot_10pct ? "CUMPLE" : "NO"}
              </div>
            </div>
          </div>

          <Panel data-testid="l13-register">
            <PanelHeader title="Registrar decisión" sub="Registro de destino (listo para la verificación que anuncia el Decreto 792/26 Art. 6)" />
            <div className="flex flex-wrap items-end gap-2 px-4 pb-4">
              <textarea
                data-testid="l13-note"
                value={note}
                onChange={(e) => setNote(e.target.value)}
                rows={1}
                placeholder="Nota (opcional)"
                className="min-w-[200px] flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-[13px] text-slate-100"
              />
              <button
                type="button"
                data-testid="l13-accept"
                disabled={regBusy}
                onClick={() => void register(true)}
                className="rounded-lg bg-emerald-500 px-3 py-2 text-[12px] font-semibold text-slate-950 disabled:opacity-50"
              >
                Aceptar
              </button>
              <button
                type="button"
                data-testid="l13-correct"
                disabled={regBusy}
                onClick={() => void register(false)}
                className="rounded-lg border border-slate-600 px-3 py-2 text-[12px] text-slate-200 disabled:opacity-50"
              >
                Corregir
              </button>
              {regOk ? (
                <p data-testid="l13-reg-ok" className="w-full text-[12px] text-emerald-300">
                  {regOk}
                </p>
              ) : null}
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
