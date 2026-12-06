"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { DecisionResult, ObservationResult, ScenarioDetail, SharingPreview } from "@/lib/types";
import { DECISION_LABEL } from "@/lib/labels";
import { num } from "@/lib/format";
import { Block, Button, ErrorNote, Panel, PanelHeader, Spinner } from "./ui";

type Msg = { role: "user" | "assistant" | "error"; text: string; tools?: string[] };

const QUICK = [
  "¿Qué oportunidad se detectó?",
  "¿De qué fuentes salen los datos?",
  "¿Qué experiencias aplican?",
  "¿Cuál es el beneficio económico?",
  "¿Qué falta confirmar?",
];

function Chat({ scenarioId }: { scenarioId: string }) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [card, setCard] = useState<Record<string, unknown> | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "nearest" });
  }, [msgs, loading]);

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
      const modeTag = r.mode ? `${r.mode} · ` : "";
      const val = r.validation?.ok === false ? " · validación corregida" : "";
      setMsgs((m) => [
        ...m,
        { role: "assistant", text: `${modeTag}${r.state ?? ""}${val}\n${r.answer}`, tools: r.tools_used },
      ]);
      const cards = (r.cards as Record<string, unknown>[] | undefined) || [];
      setCard(cards.find((c) => c.type === "proposal_preview") || cards[0] || null);
    } catch (e) {
      setMsgs((m) => [...m, { role: "error", text: `Error del agente: ${(e as Error).message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="scroll-thin max-h-[260px] min-h-[96px] space-y-1.5 overflow-y-auto rounded border border-slate-200 bg-slate-50/60 p-2">
        {msgs.length === 0 && (
          <p className="text-[11.5px] text-slate-500">
            Agente industrial controlado: tools → validación → respuesta. LLM opcional en el servidor. No inventa
            costos ni aprueba solo.
          </p>
        )}
        {card && (
          <div className="rounded border border-petrol-200 bg-petrol-50/60 px-2 py-1.5 text-[11px] text-slate-800">
            <div className="font-semibold text-petrol-900">{String(card.title ?? "Propuesta")}</div>
            <p className="mt-0.5 text-slate-600">Requiere confirmación humana antes de evaluar con OR-Tools.</p>
            <button
              type="button"
              className="mt-1 rounded bg-petrol-900 px-2 py-1 text-[11px] text-white"
              disabled={loading}
              onClick={() => send("", true)}
            >
              Confirmar y evaluar
            </button>
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex justify-end" : ""}>
            <div
              className={`max-w-[92%] rounded px-2 py-1 text-[12px] leading-snug ${
                m.role === "user"
                  ? "bg-petrol-900 text-white"
                  : m.role === "error"
                    ? "border border-red-200 bg-red-50 text-red-700"
                    : "border border-slate-200 bg-white text-slate-800"
              }`}
            >
              {m.text}
              {m.tools && m.tools.length > 0 && (
                <div className="mt-0.5 font-mono text-[10px] text-slate-400">herramienta: {m.tools.join(", ")}</div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex items-center gap-1.5 text-[11px] text-slate-500">
            <Spinner /> consultando evidencia…
          </div>
        )}
        <div ref={endRef} />
      </div>
      <div className="mt-1.5 flex flex-wrap gap-1">
        {QUICK.map((q) => (
          <button
            key={q}
            type="button"
            disabled={loading}
            onClick={() => send(q)}
            className="rounded-sm border border-slate-200 bg-white px-1.5 py-0.5 text-[11px] text-slate-600 hover:border-petrol-700 hover:text-petrol-900 disabled:opacity-50"
          >
            {q}
          </button>
        ))}
      </div>
      <form
        className="mt-1.5 flex gap-1.5"
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={2000}
          placeholder="Preguntar al asistente…"
          className="min-w-0 flex-1 rounded border border-slate-300 px-2 py-1.5 text-[12px] focus:border-petrol-700 focus:outline-none"
        />
        <Button type="submit" variant="primary" disabled={loading || !input.trim()}>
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
    <div>
      <p className="text-[12px] text-slate-700">¿En el cambio de turno se reducen las posiciones de descarga disponibles?</p>
      <div className="mt-1.5 flex gap-1">
        {opts.map((o) => (
          <button
            key={o.label}
            type="button"
            onClick={() => setAnswer(o.v)}
            className={`rounded border px-2.5 py-1 text-[12px] ${
              answer === o.v ? "border-petrol-900 bg-petrol-900 text-white" : "border-slate-300 bg-white text-slate-700 hover:border-petrol-700"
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
        maxLength={2000}
        placeholder="Observación de campo (opcional)"
        className="mt-1.5 w-full resize-none rounded border border-slate-300 px-2 py-1.5 text-[12px] focus:border-petrol-700 focus:outline-none"
      />
      <Button onClick={submit} disabled={loading || answer === undefined} className="mt-1">
        {loading && <Spinner />}
        Registrar borrador
      </Button>
      {error && (
        <div className="mt-1.5">
          <ErrorNote message={error} />
        </div>
      )}
      {draft && (
        <div className="mt-2 rounded border border-slate-200 bg-slate-50 px-2 py-1.5 text-[11.5px]">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10.5px] text-slate-400">{draft.observation_id.slice(0, 8)}</span>
            <span
              className={`text-[11px] ${
                state === "confirmed" ? "text-petrol-900" : state === "discarded" ? "text-slate-400" : "text-amber-700"
              }`}
            >
              {state === "confirmed" ? "Confirmada por operador" : state === "discarded" ? "Descartada" : draft.status}
            </span>
          </div>
          <p className="font-mono text-[10.5px] text-slate-600">
            shift_capacity_reduced = {String(draft.fields.shift_capacity_reduced)}
          </p>
          <p className="text-slate-500">{draft.note}</p>
          {state === "draft" && (
            <div className="mt-1 flex gap-1">
              <Button variant="primary" onClick={() => setState("confirmed")}>
                Confirmar
              </Button>
              <Button variant="ghost" onClick={() => setState("discarded")}>
                Descartar
              </Button>
            </div>
          )}
          {state === "confirmed" && (
            <p className="mt-0.5 text-[11px] text-slate-500">
              Queda como evidencia humana del escenario; no recalcula la economía con texto libre.
            </p>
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
        ? "Sin decisión aún. Al aprobar, el caso se agrega a la memoria como experiencia experimental con su contexto (material, mecanismo, evidencia)."
        : "Sin decisión aún. Mantener el modelo también se registra: refuerza que el supuesto vigente es adecuado en este contexto.";
  } else if (last.action === "approve_experimental") {
    text = `Experiencia candidata para la memoria: ${change} · familia ${detail.family}. Estado VALIDATED_EXPERIMENTAL, sin efecto en operación real.`;
  } else if (last.action === "reject") {
    text = "Rechazo registrado: la propuesta no se agrega a la memoria y sirve como contraejemplo en contextos similares.";
  } else if (last.action === "keep_model") {
    text = "Se conserva el supuesto vigente; el caso refuerza la abstención cuando la evidencia no justifica cambio.";
  } else {
    text = "Pendiente de información: la oportunidad queda abierta hasta recibir la confirmación de campo.";
  }

  return (
    <div>
      <p className="text-[12px] leading-snug text-slate-700">{text}</p>
      {decisions.length > 0 && (
        <ul className="mt-1.5 space-y-0.5">
          {decisions.map((d) => (
            <li key={d.decision_id} className="flex items-center justify-between text-[11px]">
              <span className="text-slate-600">{DECISION_LABEL[d.action] ?? d.action}</span>
              <span className="font-mono text-[10px] text-slate-400">{d.decision_id.slice(0, 8)}</span>
            </li>
          ))}
        </ul>
      )}
      <p className="mt-1 text-[10.5px] text-slate-500">
        Memoria de experiencias generada por simulador, no por ingenieros reales.
      </p>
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
    <div className="text-[11.5px]">
      <p className="text-slate-700">
        Compartir con otras organizaciones solo con campos autorizados y aprobación humana. No se publica automáticamente.
      </p>
      {error && <p className="mt-1 text-[11px] text-slate-400">Vista previa no disponible ({error}).</p>}
      {data && (
        <div className="mt-1.5 grid grid-cols-2 gap-2">
          <div>
            <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Se comparte</div>
            <ul className="font-mono text-[10.5px] text-slate-600">
              {data.authorized_fields.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
          </div>
          <div>
            <div className="text-[10.5px] uppercase tracking-wider text-slate-500">Excluido (privado)</div>
            <ul className="font-mono text-[10.5px] text-slate-400 line-through decoration-slate-300">
              {data.private_fields_excluded.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
      {data && (
        <p className="mt-1 text-[11px] text-slate-500">
          Estado: <span className="font-mono">{data.status}</span>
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
  return (
    <Panel className="h-full">
      <PanelHeader
        title="Agente industrial"
        right={
          <span className="shrink-0 whitespace-nowrap rounded-sm border border-slate-300 px-1.5 py-px font-mono text-[10px] text-slate-600">
            /api/agent/turn · validado
          </span>
        }
      />
      <div className="scroll-thin min-h-0 flex-1 overflow-y-auto">
        <Block title="Consultar evidencia">
          <Chat scenarioId={scenarioId} />
        </Block>
        <Block title="Confirmación humana" right={<span className="text-[10.5px] text-amber-700">pendiente de campo</span>}>
          <HumanConfirmation scenarioId={scenarioId} />
        </Block>
        <Block title="Aprendizaje">
          <Learning detail={detail} decisions={decisions} />
        </Block>
        <Block title="Compartir aprendizaje">
          <Sharing scenarioId={scenarioId} />
        </Block>
      </div>
    </Panel>
  );
}
