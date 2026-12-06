"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { DecisionResult, ObservationResult, ScenarioDetail, SharingPreview } from "@/lib/types";
import { DECISION_LABEL } from "@/lib/labels";
import { num } from "@/lib/format";
import { Button, ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type Msg = { role: "user" | "assistant" | "error"; text: string; meta?: string };

const QUICK = [
  "¿Qué oportunidad se detectó?",
  "¿De qué fuentes salen los datos?",
  "¿Qué experiencias aplican?",
  "¿Cuál es el beneficio económico?",
  "¿Qué falta confirmar?",
];

type Tab = "chat" | "campo" | "aprendizaje";

function Chat({ scenarioId }: { scenarioId: string }) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [card, setCard] = useState<Record<string, unknown> | null>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const boxRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [msgs, loading, card]);

  useEffect(() => {
    setSessionId(null);
    setCard(null);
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
      const mode = String(r.mode || "");
      const safe =
        mode.includes("deterministic") || mode.includes("validation")
          ? "respuesta verificada"
          : mode.startsWith("llm")
            ? "asistente + tools"
            : "verificado";
      setMsgs((m) => [...m, { role: "assistant", text: r.answer || "Sin respuesta del motor.", meta: safe }]);
      const cards = (r.cards as Record<string, unknown>[] | undefined) || [];
      const proposal = cards.find((c) => c.type === "proposal_preview");
      const econ = cards.find((c) => c.type === "economics");
      setCard(proposal || econ || null);
      if (confirm) setCard(null);
    } catch (e) {
      setMsgs((m) => [...m, { role: "error", text: `Error del agente: ${(e as Error).message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <div
        ref={boxRef}
        className="scroll-thin min-h-[280px] flex-1 space-y-2 overflow-y-auto rounded-md border border-slate-200 bg-slate-50/80 p-3"
      >
        {msgs.length === 0 && (
          <div className="space-y-2 py-2">
            <p className="text-[13px] leading-relaxed text-slate-600">
              Preguntá en español. El agente usa herramientas del motor (economía, fuentes, experiencias). No inventa
              costos.
            </p>
            <p className="text-[12px] text-slate-500">Ejemplos rápidos abajo, o escribí tu propia estrategia.</p>
          </div>
        )}
        {card && (
          <div className="rounded-md border border-petrol-300 bg-white px-3 py-2.5 text-[13px] text-slate-800 shadow-sm">
            <div className="font-semibold text-petrol-900">{String(card.title ?? "Resultado")}</div>
            {card.type === "proposal_preview" && (
              <>
                <p className="mt-1 text-[12px] text-slate-600">Confirmá antes de evaluar con el motor matemático.</p>
                <button
                  type="button"
                  className="mt-2 rounded bg-petrol-900 px-3 py-1.5 text-[12px] font-medium text-white disabled:opacity-50"
                  disabled={loading}
                  onClick={() => send("", true)}
                >
                  Confirmar y evaluar
                </button>
              </>
            )}
            {card.type === "economics" && (
              <p className="mt-1 font-mono text-[12px] text-slate-700">
                Neto prospectivo: {String((card.body as Record<string, unknown>)?.net_benefit ?? "—")} USD ·{" "}
                {String((card.body as Record<string, unknown>)?.horizon ?? "prospectivo")}
              </p>
            )}
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : "flex justify-start"}>
            <div
              className={`max-w-[95%] whitespace-pre-wrap rounded-md px-3 py-2 text-[13px] leading-relaxed ${
                m.role === "user"
                  ? "bg-petrol-900 text-white"
                  : m.role === "error"
                    ? "border border-red-200 bg-red-50 text-red-700"
                    : "border border-slate-200 bg-white text-slate-800 shadow-sm"
              }`}
            >
              {m.text}
              {m.meta && m.role === "assistant" && (
                <div className="mt-1.5 text-[10.5px] uppercase tracking-wide text-slate-400">{m.meta}</div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-2 text-[12px] text-slate-500">
            <Spinner /> Consultando motor y evidencias…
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
            className="rounded border border-slate-200 bg-white px-2 py-1 text-[12px] text-slate-700 hover:border-petrol-700 hover:text-petrol-900 disabled:opacity-50"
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
          placeholder="Escribí tu pregunta o estrategia…"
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
  const [state, setState] = useState<"draft" | "confirmed" | "discarded" | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    setLoading(true);
    setError(null);
    try {
      const body =
        text.trim() ||
        (answer === true
          ? "Confirmo: en cambio de turno se reducen posiciones de descarga."
          : answer === false
            ? "En cambio de turno no se reducen posiciones de descarga."
            : "No sé si en cambio de turno se reducen posiciones de descarga.");
      const r = await api.observe(scenarioId, body, answer ?? null);
      setDraft(r);
      setState("draft");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }

  const opts: { v: boolean | null; label: string }[] = [
    { v: true, label: "Sí" },
    { v: false, label: "No" },
    { v: null, label: "No sé" },
  ];

  return (
    <div className="space-y-2 p-1">
      <p className="text-[13px] text-slate-700">¿En el cambio de turno se reducen las posiciones de descarga?</p>
      <div className="flex gap-1.5">
        {opts.map((o) => (
          <button
            key={o.label}
            type="button"
            onClick={() => setAnswer(o.v)}
            className={`rounded border px-3 py-1.5 text-[13px] ${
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
        rows={3}
        maxLength={2000}
        placeholder="Observación de campo (opcional)"
        className="w-full resize-none rounded border border-slate-300 px-3 py-2 text-[13px] focus:border-petrol-700 focus:outline-none"
      />
      <Button onClick={submit} disabled={loading || answer === undefined}>
        {loading && <Spinner />}
        Registrar borrador
      </Button>
      {error && <ErrorNote message={error} />}
      {draft && (
        <div className="rounded border border-slate-200 bg-slate-50 px-3 py-2 text-[12px]">
          <div className="flex justify-between">
            <span className="font-mono text-slate-400">{draft.observation_id.slice(0, 8)}</span>
            <span className={state === "confirmed" ? "text-petrol-900" : "text-amber-700"}>
              {state === "confirmed" ? "Confirmada" : state === "discarded" ? "Descartada" : draft.status}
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
      ? `unload_h=${num(pc.unload_h, 2)}${pc.unload_night_h ? `; unload_night_h=${num(pc.unload_night_h, 2)}` : ""}`
      : "sin cambio";

  let text: string;
  if (!last) {
    text =
      o.classification === "candidate"
        ? "Sin decisión aún. Al aprobar, el caso se agrega a la memoria experimental con su contexto."
        : "Sin decisión aún. Mantener el modelo también se registra cuando corresponde.";
  } else if (last.action === "approve_experimental") {
    text = `Experiencia candidata: ${change} · familia ${detail.family}. VALIDATED_EXPERIMENTAL.`;
  } else if (last.action === "reject") {
    text = "Rechazo registrado: no se agrega a memoria como experiencia positiva.";
  } else if (last.action === "keep_model") {
    text = "Se conserva el supuesto vigente.";
  } else {
    text = "Pendiente de información de campo.";
  }

  return (
    <div className="space-y-2 p-1 text-[13px]">
      <p className="leading-relaxed text-slate-700">{text}</p>
      {decisions.length > 0 && (
        <ul className="space-y-1">
          {decisions.map((d) => (
            <li key={d.decision_id} className="flex justify-between text-[12px]">
              <span>{DECISION_LABEL[d.action] ?? d.action}</span>
              <span className="font-mono text-slate-400">{d.decision_id.slice(0, 8)}</span>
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
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .sharingPreview(scenarioId)
      .then((d) => alive && setData(d))
      .catch((e: Error) => alive && setError(e.message));
    return () => {
      alive = false;
    };
  }, [scenarioId]);

  return (
    <div className="mt-3 border-t border-slate-100 pt-2 text-[12px]">
      <p className="text-slate-600">Compartir solo con campos autorizados y aprobación humana.</p>
      {error && <p className="mt-1 text-slate-400">Vista previa no disponible.</p>}
      {data && (
        <p className="mt-1 text-slate-500">
          Estado: <span className="font-mono">{data.status}</span> · {data.authorized_fields.length} campos
          autorizados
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
      <PanelHeader
        title="Asistente industrial"
        sub="Motor + evidencia · sin inventar costos"
        right={
          <span className="shrink-0 rounded-sm border border-slate-300 bg-white px-1.5 py-0.5 font-mono text-[10px] text-slate-600">
            /api/agent/turn
          </span>
        }
      />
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
