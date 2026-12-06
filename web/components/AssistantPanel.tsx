"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { DecisionResult, ObservationResult, ScenarioDetail, SharingPreview } from "@/lib/types";
import { DECISION_LABEL } from "@/lib/labels";
import { num } from "@/lib/format";
import { Button, ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type Msg = {
  role: "user" | "assistant" | "error";
  text: string;
  meta?: string;
  card?: Record<string, unknown> | null;
};

const QUICK = [
  "¿Qué oportunidad se detectó?",
  "¿De qué fuentes salen los datos?",
  "¿Qué experiencias aplican?",
  "¿Cuál es el beneficio económico?",
  "¿Qué falta confirmar?",
];

type Tab = "chat" | "campo" | "aprendizaje";

function modeLabel(mode: string): string {
  if (mode === "ERROR" || mode.startsWith("ERROR")) return "ERROR";
  if (mode === "security_block") return "bloqueo de seguridad";
  if (mode.includes("llm") || mode.includes("investigator")) return "LLM investigador";
  return mode || "desconocido";
}

function ExperienceCard({ body }: { body: Record<string, unknown> }) {
  const applicable = (body.applicable as Array<Record<string, unknown>>) || [];
  const rejected = (body.rejected as Array<Record<string, unknown>>) || [];
  return (
    <div className="mt-2 space-y-2 border-t border-slate-100 pt-2">
      {applicable.length > 0 && (
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wide text-petrol-800">Aplicables</div>
          <ul className="mt-1 space-y-1.5">
            {applicable.map((e, i) => (
              <li key={i} className="rounded border border-emerald-100 bg-emerald-50/60 px-2.5 py-1.5 text-[12.5px] text-slate-800">
                <span className="font-medium">{String(e.title)}</span>
                <span className="text-slate-500"> · {String(e.material)}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
      {rejected.length > 0 && (
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-500">No aplicables</div>
          <ul className="mt-1 space-y-1">
            {rejected.map((e, i) => (
              <li key={i} className="rounded border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-[12px] text-slate-600">
                {String(e.title)} · {String(e.material)} — {String(e.reason)}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function EconomicsCard({ body }: { body: Record<string, unknown> }) {
  return (
    <div className="mt-2 grid grid-cols-3 gap-2 border-t border-slate-100 pt-2 text-center">
      <div className="rounded bg-slate-50 px-2 py-1.5">
        <div className="text-[10px] uppercase text-slate-500">Neto</div>
        <div className="font-semibold text-petrol-900">{num(Number(body.net_benefit), 0)} USD</div>
      </div>
      <div className="rounded bg-slate-50 px-2 py-1.5">
        <div className="text-[10px] uppercase text-slate-500">Bruto</div>
        <div className="text-slate-800">{num(Number(body.gross_saving), 0)}</div>
      </div>
      <div className="rounded bg-slate-50 px-2 py-1.5">
        <div className="text-[10px] uppercase text-slate-500">Implementar</div>
        <div className="text-slate-800">{num(Number(body.implement_cost), 0)}</div>
      </div>
    </div>
  );
}

function Chat({ scenarioId }: { scenarioId: string }) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [pendingCard, setPendingCard] = useState<Record<string, unknown> | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [msgs, loading, pendingCard]);

  useEffect(() => {
    setSessionId(null);
    setPendingCard(null);
    setMsgs([]);
  }, [scenarioId]);

  async function send(text: string, confirm = false) {
    const q = text.trim();
    if ((!q && !confirm) || loading) return;
    if (q) {
      setInput("");
      setMsgs((m) => [...m, { role: "user", text: q }]);
    }
    setLoading(true);
    try {
      const r = await api.agentTurn(scenarioId, q || "Confirmo la propuesta para evaluar", {
        session_id: sessionId,
        confirm_proposal: confirm,
        prefer_llm: true,
      });
      if (r.session_id) setSessionId(r.session_id);
      const cards = (r.cards as Record<string, unknown>[] | undefined) || [];
      const proposal = cards.find((c) => c.type === "proposal_preview");
      const display =
        cards.find((c) => c.type === "experiences" || c.type === "economics") || null;
      setPendingCard(proposal || null);
      if (confirm) setPendingCard(null);
      const mode = String(r.mode || "");
      const isErr = mode === "ERROR" || mode.startsWith("ERROR") || String(r.answer || "").startsWith("ERROR");
      setMsgs((m) => [
        ...m,
        {
          role: isErr ? "error" : "assistant",
          text: r.answer || "ERROR: sin respuesta del LLM.",
          meta: modeLabel(mode),
          card: isErr ? null : display,
        },
      ]);
    } catch (e) {
      setMsgs((m) => [...m, { role: "error", text: `Error del agente: ${(e as Error).message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div className="scroll-thin min-h-[280px] flex-1 space-y-2.5 overflow-y-auto rounded-md border border-slate-200 bg-slate-50/80 p-3">
        {msgs.length === 0 && (
          <div className="space-y-2 py-2">
            <p className="text-[13px] leading-relaxed text-slate-600">
              Preguntá en español. El asistente consulta evidencias del motor (economía, fuentes, experiencias) y no
              inventa costos.
            </p>
            <p className="text-[12px] text-slate-500">Usá los atajos o proponé una estrategia libre.</p>
          </div>
        )}
        {pendingCard && (
          <div className="rounded-md border border-petrol-300 bg-white px-3 py-2.5 text-[13px] text-slate-800 shadow-sm">
            <div className="font-semibold text-petrol-900">{String(pendingCard.title ?? "Propuesta")}</div>
            <p className="mt-1 text-[12px] text-slate-600">Confirmá antes de evaluar con el optimizador.</p>
            <button
              type="button"
              className="mt-2 rounded bg-petrol-900 px-3 py-1.5 text-[12px] font-medium text-white disabled:opacity-50"
              disabled={loading}
              onClick={() => send("", true)}
            >
              Confirmar y evaluar
            </button>
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : "flex justify-start"}>
            <div
              className={`max-w-[95%] rounded-md px-3 py-2.5 text-[13px] leading-relaxed ${
                m.role === "user"
                  ? "bg-petrol-900 text-white"
                  : m.role === "error"
                    ? "border border-red-200 bg-red-50 text-red-700"
                    : "border border-slate-200 bg-white text-slate-800 shadow-sm"
              }`}
            >
              <div className="whitespace-pre-wrap">{m.text}</div>
              {m.card?.type === "experiences" && m.card.body != null ? (
                <ExperienceCard body={m.card.body as Record<string, unknown>} />
              ) : null}
              {m.card?.type === "economics" && m.card.body != null ? (
                <EconomicsCard body={m.card.body as Record<string, unknown>} />
              ) : null}
              {m.meta && (
                <div
                  className={`mt-2 text-[10.5px] tracking-wide ${
                    m.role === "error" ? "font-semibold text-red-600" : "text-slate-400"
                  }`}
                >
                  {m.meta}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-2 text-[12px] text-slate-500">
            <Spinner /> Consultando evidencias…
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="flex flex-wrap gap-1.5">
        {QUICK.map((q) => (
          <button
            key={q}
            type="button"
            disabled={loading}
            onClick={() => send(q)}
            className="rounded-full border border-slate-200 bg-white px-2.5 py-1 text-[11.5px] text-slate-700 hover:border-petrol-700 hover:text-petrol-900 disabled:opacity-50"
          >
            {q}
          </button>
        ))}
      </div>

      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={2000}
          placeholder="Pregunta o estrategia…"
          className="min-w-0 flex-1 rounded-md border border-slate-300 px-3 py-2.5 text-[13px] focus:border-petrol-700 focus:outline-none"
        />
        <Button type="submit" variant="primary" disabled={loading || !input.trim()} className="px-4 py-2.5 text-[13px]">
          Enviar
        </Button>
      </form>
    </div>
  );
}

function HumanConfirmation({ scenarioId }: { scenarioId: string }) {
  const [answer, setAnswer] = useState<boolean | null | undefined>(undefined);
  const [text, setText] = useState("");
  const [draft, setDraft] = useState<ObservationResult | null>(null);
  const [state, setState] = useState<"idle" | "draft" | "confirmed" | "discarded">("idle");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    setLoading(true);
    setError(null);
    try {
      const body =
        (answer === true
          ? "En el cambio de turno se reducen las posiciones de descarga."
          : answer === false
            ? "En el cambio de turno no se reducen las posiciones de descarga."
            : "No sé si en el cambio de turno se reducen las posiciones.") + (text ? ` ${text}` : "");
      const r = await api.observe(scenarioId, body, answer ?? null);
      setDraft(r);
      setState("draft");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  const options: { v: boolean | null; label: string }[] = [
    { v: true, label: "Sí" },
    { v: false, label: "No" },
    { v: null, label: "No sé" },
  ];

  return (
    <div className="space-y-3 p-1 text-[13px]">
      <div>
        <p className="font-medium text-slate-800">Confirmación de campo</p>
        <p className="mt-1 text-[12px] text-slate-500">Pendiente · no reemplaza datos del adaptador</p>
      </div>
      <p className="leading-relaxed text-slate-700">
        ¿En el cambio de turno se reducen las posiciones de descarga disponibles?
      </p>
      <div className="flex flex-wrap gap-2">
        {options.map((o) => (
          <button
            key={String(o.v)}
            type="button"
            onClick={() => setAnswer(o.v)}
            className={`rounded-md border px-3 py-1.5 text-[12px] ${
              answer === o.v ? "border-petrol-900 bg-petrol-900 text-white" : "border-slate-300 bg-white text-slate-700"
            }`}
          >
            {o.label}
          </button>
        ))}
      </div>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={2}
        placeholder="Nota opcional del ingeniero…"
        className="w-full rounded-md border border-slate-300 px-3 py-2 text-[12px] focus:border-petrol-700 focus:outline-none"
      />
      <Button onClick={submit} disabled={loading || answer === undefined}>
        Registrar borrador
      </Button>
      {error && <ErrorNote message={error} />}
      {draft && (
        <div className="rounded border border-slate-200 bg-slate-50 px-3 py-2 text-[12px]">
          <div className="flex justify-between">
            <span className="text-slate-500">Borrador listo</span>
            <span className={state === "confirmed" ? "text-petrol-900" : "text-amber-700"}>
              {state === "confirmed" ? "Confirmada" : state === "discarded" ? "Descartada" : "Pendiente de aprobación"}
            </span>
          </div>
          <p className="mt-1 text-slate-600">{draft.note}</p>
          {state === "draft" && (
            <div className="mt-2 flex gap-1.5">
              <Button variant="primary" onClick={() => setState("confirmed")}>
                Confirmar
              </Button>
              <Button variant="ghost" onClick={() => setState("discarded")}>
                Descartar
              </Button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function Learning({ detail, decisions }: { detail: ScenarioDetail; decisions: DecisionResult[] }) {
  const last = decisions[decisions.length - 1];
  const o = detail.opportunity;
  const pc = o.proposed_change ?? {};
  const change =
    pc.unload_h !== undefined
      ? `descarga ${num(pc.unload_h, 2)} h${pc.unload_night_h ? ` / noche ${num(pc.unload_night_h, 2)} h` : ""}`
      : "sin cambio de modelo";

  let text: string;
  if (!last) {
    text =
      "Todavía no hay una decisión registrada. Cuando apruebes una evaluación, se guarda como experiencia experimental con su contexto.";
  } else if (last.action === "approve_experimental") {
    text = `Experiencia candidata registrada: ${change}. Estado experimental de laboratorio.`;
  } else if (last.action === "reject") {
    text = "Rechazo registrado: no se agrega como experiencia positiva.";
  } else if (last.action === "keep_model") {
    text = "Se conserva el supuesto vigente.";
  } else {
    text = "Pendiente de más información de campo.";
  }

  return (
    <div className="space-y-3 p-1 text-[13px]">
      <div>
        <p className="font-medium text-slate-800">Aprendizaje colectivo</p>
        <p className="mt-1 text-[12px] leading-relaxed text-slate-500">
          Memoria generada por el simulador de laboratorio. No son registros de ingenieros reales.
        </p>
      </div>
      <p className="leading-relaxed text-slate-700">{text}</p>
      {decisions.length > 0 && (
        <ul className="space-y-1 border-t border-slate-100 pt-2">
          {decisions.map((d) => (
            <li key={d.decision_id} className="flex justify-between text-[12px] text-slate-600">
              <span>{DECISION_LABEL[d.action] ?? d.action}</span>
              <span className="text-slate-400">registrado</span>
            </li>
          ))}
        </ul>
      )}
      <Sharing scenarioId={detail.demo_id} />
    </div>
  );
}

function Sharing({ scenarioId }: { scenarioId: string }) {
  const [data, setData] = useState<SharingPreview | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .sharingPreview(scenarioId)
      .then((d) => alive && setData(d))
      .catch(() => alive && setData(null));
    return () => {
      alive = false;
    };
  }, [scenarioId]);

  return (
    <div className="border-t border-slate-100 pt-3 text-[12px]">
      <p className="font-medium text-slate-700">Compartir aprendizaje</p>
      <p className="mt-1 leading-relaxed text-slate-500">
        Solo con aprobación humana y campos autorizados. No se publica solo. Precios, contratos y credenciales quedan
        fuera.
      </p>
      {data && (
        <p className="mt-2 text-slate-500">
          Estado del borrador de intercambio: <span className="text-slate-700">{data.status}</span>
        </p>
      )}
    </div>
  );
}

export default function AssistantPanel({
  scenarioId,
  detail,
  decisions,
}: {
  scenarioId: string;
  detail: ScenarioDetail;
  decisions: DecisionResult[];
}) {
  const [tab, setTab] = useState<Tab>("chat");

  const tabs: { id: Tab; label: string }[] = [
    { id: "chat", label: "Conversación" },
    { id: "campo", label: "Campo" },
    { id: "aprendizaje", label: "Aprendizaje" },
  ];

  return (
    <Panel className="h-full min-h-0">
      <PanelHeader title="Asistente industrial" sub="Evidencias del motor · sin inventar costos" />
      <div className="flex shrink-0 gap-1 border-b border-slate-200 bg-white px-2 pt-2">
        {tabs.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setTab(t.id)}
            className={`rounded-t px-3 py-1.5 text-[12px] font-medium ${
              tab === t.id
                ? "border border-b-0 border-slate-200 bg-slate-50 text-petrol-900"
                : "text-slate-500 hover:text-slate-800"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className="flex min-h-0 flex-1 flex-col overflow-hidden p-3">
        {tab === "chat" && <Chat scenarioId={scenarioId} />}
        {tab === "campo" && (
          <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
            <HumanConfirmation scenarioId={scenarioId} />
          </div>
        )}
        {tab === "aprendizaje" && (
          <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
            <Learning detail={detail} decisions={decisions} />
          </div>
        )}
      </div>
    </Panel>
  );
}
