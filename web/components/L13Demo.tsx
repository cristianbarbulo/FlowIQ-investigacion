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

type CostContext = {
  headline?: string;
  canon_usd_per_m3_vigente?: number;
  canon_usd_per_m3_enero_2027?: number;
  canon_usd_per_m3_pre_julio?: number;
  agua_m3_por_pozo_mediana_oficial?: number;
  canon_usd_por_pozo_mediana_oficial_vigente?: number;
  canon_usd_por_pozo_mediana_oficial_enero_2027?: number;
  canon_usd_por_pozo_pre_descuento_aprox?: number;
  treat_usd_per_m3_range?: number[];
  reuse_service_usd_per_m3_provincia?: number;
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
    baseline_industry_reuse_pct?: number;
    meets_pilot_10pct: boolean;
    plan_spend_usd: number;
    baseline_all_dispose_usd: number;
    canon_saved_usd: number;
    improvement_vs_all_dispose_usd: number;
    canon_usd_per_m3_vigente?: number;
    canon_usd_per_m3_enero_2027?: number;
    treat_usd_per_m3?: number;
    vs_hoy_3pct?: {
      reuse_pct_hoy: number;
      canon_saved_hoy_usd: number;
      canon_saved_extra_usd: number;
      plan_spend_hoy_usd: number;
    };
  };
  cost_context?: CostContext;
  plan_view?: { assignments: Assignment[] };
  plan?: { assignments: Assignment[] };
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
  const cost = data?.cost_context;
  const kpi = data?.kpi;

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
      {cost ? (
        <div
          data-testid="l13-canon-banner"
          className="rounded-2xl border border-amber-400/40 bg-gradient-to-br from-amber-950/50 via-slate-950 to-slate-950 px-4 py-4 sm:px-5"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md bg-amber-400 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wide text-slate-950">
              Canon Neuquén
            </span>
            <span className="rounded-md border border-amber-400/40 px-1.5 py-0.5 text-[10px] uppercase text-amber-100">
              REFERENCE · Disp. 260/26 · Dec. 792/26
            </span>
          </div>
          <p className="mt-2 text-[14px] font-semibold text-white">{cost.headline}</p>
          <div className="mt-3 grid gap-2 sm:grid-cols-4">
            <div className="rounded-xl border border-slate-700 bg-slate-950/70 px-3 py-2">
              <div className="text-[10px] uppercase text-slate-500">Pre-julio</div>
              <div className="tnum text-[18px] font-semibold text-slate-200">
                USD {cost.canon_usd_per_m3_pre_julio?.toFixed(2) ?? "2.97"}/m³
              </div>
            </div>
            <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 px-3 py-2">
              <div className="text-[10px] uppercase text-amber-200/80">Vigente (jul-2026)</div>
              <div className="tnum text-[18px] font-semibold text-amber-50">
                USD {cost.canon_usd_per_m3_vigente?.toFixed(2) ?? "4.50"}/m³
              </div>
            </div>
            <div className="rounded-xl border border-red-500/35 bg-red-500/10 px-3 py-2">
              <div className="text-[10px] uppercase text-red-200/80">Enero 2027</div>
              <div className="tnum text-[18px] font-semibold text-red-50">
                USD {cost.canon_usd_per_m3_enero_2027?.toFixed(2) ?? "5.41"}/m³
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-950/70 px-3 py-2">
              <div className="text-[10px] uppercase text-slate-500">~USD / pozo (78.000 m³)</div>
              <div className="tnum text-[15px] font-semibold text-white">
                {usd(cost.canon_usd_por_pozo_mediana_oficial_vigente || 351000)} →{" "}
                {usd(cost.canon_usd_por_pozo_mediana_oficial_enero_2027 || 422000)}
              </div>
              <div className="text-[10px] text-slate-500">
                con descuentos pitch ~{usd(cost.canon_usd_por_pozo_pre_descuento_aprox || 230000)}
              </div>
            </div>
          </div>
          <p className="mt-2 text-[11px] text-slate-400">
            Tratar: USD {cost.treat_usd_per_m3_range?.[0] ?? 4.7}–{cost.treat_usd_per_m3_range?.[1] ?? 9.4}/m³
            (REFERENCE) · servicio reúso provincia ~USD {cost.reuse_service_usd_per_m3_provincia ?? 3.5}/m³
          </p>
        </div>
      ) : null}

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
          </div>

          <div>
            <div className="mb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Problemas · cuánto reusar
            </div>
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
                  <span className="block font-semibold">{c.title}</span>
                  <span className="mt-0.5 block text-[11px] text-slate-400">
                    meta {c.target_reuse_pct ?? "—"}%
                  </span>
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
            <Spinner /> Pads + distancias + canon Neuquén…
          </span>
        </Panel>
      ) : (
        <>
          <div className="grid gap-3 sm:grid-cols-4" data-testid="l13-kpi">
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-emerald-300/80">Reúso del lote</div>
              <div className="tnum text-[22px] font-semibold text-white">{kpi?.reuse_pct}%</div>
              <div className="text-[11px] text-slate-400">
                meta {kpi?.target_reuse_pct}% · industria hoy ~{kpi?.baseline_industry_reuse_pct ?? 3}%
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">Canon evitado</div>
              <div className="tnum text-[18px] font-semibold text-white">{usd(kpi?.canon_saved_usd || 0)}</div>
              <div className="text-[11px] text-slate-400">
                a USD {kpi?.canon_usd_per_m3_vigente?.toFixed(2) ?? "4.50"}/m³ vigente
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">Piloto ≥10%</div>
              <div className="text-[18px] font-semibold text-white">
                {kpi?.meets_pilot_10pct ? "CUMPLE" : "NO"}
              </div>
            </div>
            <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2.5">
              <div className="text-[10px] uppercase tracking-wider text-slate-500">Vs hoy 3%</div>
              <div className="tnum text-[15px] font-semibold text-white">
                {kpi?.vs_hoy_3pct
                  ? `+${usd(kpi.vs_hoy_3pct.canon_saved_extra_usd)} canon`
                  : "baseline industria"}
              </div>
            </div>
          </div>

          <Panel data-testid="l13-pads">
            <PanelHeader
              title="Pads · flowback disponible y fractura próxima"
              sub="Agua pozo REAL_PUBLIC (Adjunto IV) · lote/coords demo"
            />
            <div className="divide-y divide-slate-800">
              {data.pads.map((p) => (
                <div
                  key={p.id}
                  className="flex flex-wrap items-baseline justify-between gap-2 px-4 py-2.5 text-[12.5px]"
                >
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
            <PanelHeader
              title="Propuesta · destino de cada lote"
              sub="Reúso cercano vs sumidero · tratar 4,7–9,4 USD/m³ REFERENCE · flete ASSUMPTION"
            />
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
                    {a.costs.canon_saved_usd ? ` · canon evitado ${usd(a.costs.canon_saved_usd)}` : ""}
                  </p>
                </div>
              ))}
            </div>
            <div className="border-t border-slate-800 px-4 py-3 text-[12px] text-slate-300">
              Plan {usd(kpi?.plan_spend_usd || 0)} · tirar todo a sumidero {usd(kpi?.baseline_all_dispose_usd || 0)} ·
              canon evitado {usd(kpi?.canon_saved_usd || 0)}
            </div>
          </Panel>

          <Panel data-testid="l13-register">
            <PanelHeader
              title="Registro / trazabilidad"
              sub="Aceptar o corregir — ficha Disp. 260/26 · misma memoria del equipo"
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
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
