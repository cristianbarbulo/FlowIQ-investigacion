import type { DecisionAction } from "./types";

export const SCENARIO_ORDER = ["A_mejora", "B_incompatible", "C_sin_mejora"] as const;

export const SCENARIO_SHORT: Record<string, string> = {
  A_mejora: "A · Candidato",
  B_incompatible: "B · Incompatible",
  C_sin_mejora: "C · Sin mejora",
};

/** Nombres legibles — nunca mostrar ids técnicos en flujo principal */
export const PROFILE_LABEL: Record<string, string> = {
  sim_continuity: "Continuidad",
  sim_cost: "Eficiencia económica",
  sim_conservative: "Conservador",
  sim_explorer: "Exploración",
  custom: "Mi criterio",
};

export const HYPOTHESIS: Record<string, string> = {
  shift_effect: "Efecto de cambio de turno: la descarga se ralentiza en una franja horaria",
  modelo_adecuado: "El modelo vigente describe bien la descarga observada",
};

export const OPP_CLASS: Record<string, { label: string; tone: "warn" | "neutral" }> = {
  candidate: { label: "Candidata — requiere validación humana", tone: "warn" },
  none: { label: "Sin oportunidad justificable", tone: "neutral" },
  adequate: { label: "Modelo adecuado", tone: "neutral" },
};

export const VALIDATION_STATE: Record<string, string> = {
  pending_human: "Pendiente de decisión humana",
  no_change: "Sin cambio propuesto",
};

export const REJECT_REASON: Record<string, string> = {
  material_incompatible: "Material incompatible (agua ≠ arena)",
  source_was_inadmissible: "Fuente original inadmisible / obsoleta",
  model_already_adequate: "El modelo vigente ya es adecuado",
  tagged_incompatible: "Etiquetada como incompatible",
  obsolete: "Obsoleta",
  ok: "Contexto comparable",
};

export const DECISIONS: { action: DecisionAction; label: string; hint: string }[] = [
  { action: "approve_experimental", label: "Aprobar experimental", hint: "Registra aprobación en laboratorio; no toca operación real" },
  { action: "request_info", label: "Pedir información", hint: "Solicita datos faltantes antes de decidir" },
  { action: "keep_model", label: "Mantener modelo", hint: "Conserva el supuesto vigente" },
  { action: "reject", label: "Rechazar", hint: "Descarta la oportunidad" },
];

export const DECISION_LABEL: Record<DecisionAction, string> = Object.fromEntries(
  DECISIONS.map((d) => [d.action, d.label]),
) as Record<DecisionAction, string>;

export const METHOD_LABEL: Record<string, string> = {
  A_original: "A · Modelo original",
  B_statistical: "B · Estadístico",
  C_events: "C · Eventos (referencia)",
  D_structured: "D · Estructurado",
  E_flowiq: "E · FlowIQ",
  F_oracle: "F · Oráculo (cota)",
};

export const SOURCE_STATUS: Record<string, { label: string; tone: "info" | "neutral" | "warn" }> = {
  verified_public: { label: "Verificada", tone: "info" },
  simulated_adapter: { label: "Adaptador simulado", tone: "neutral" },
  experimental: { label: "Experimental", tone: "warn" },
};

export const TMS_NOTE = "Avancargo/TMS compatible — adaptador experimental, integración real pendiente.";

export function reasonLabel(r: string): string {
  const [k, v] = r.split("=");
  if (v === undefined) return r;
  const n = Number(v);
  const fmt = Number.isFinite(n) ? n.toLocaleString("es-AR", { maximumFractionDigits: 3 }) : v;
  switch (k) {
    case "mean":
      return `Media observada ${fmt} h`;
    case "dev":
      return `Desviación relativa ${fmt}`;
    case "night-day":
      return `Diferencia noche − día ${fmt} h`;
    case "believed":
      return `Supuesto vigente ${fmt} h`;
    default:
      return r;
  }
}
