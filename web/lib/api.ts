import type {
  ChatResponse,
  CriteriaCompare,
  CriteriaProfile,
  DecisionAction,
  DecisionResult,
  EvaluationPrecomputed,
  EvaluationRun,
  Experience,
  Health,
  ObservationResult,
  ResearchResults,
  ScenarioDetail,
  ScenarioList,
  SharingPreview,
  Source,
} from "./types";

export const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "content-type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* cuerpo no JSON */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

const post = <T>(path: string, body: unknown) => request<T>(path, { method: "POST", body: JSON.stringify(body) });

export const api = {
  health: () => request<Health>("/api/health"),
  logiriseFlow: (collaborative = false, record = false) =>
    post<Record<string, unknown>>("/api/logirise/flow", { collaborative, record }),
  logiriseEarlyWarning: () => request<Record<string, unknown>>("/api/logirise/early-warning"),
  logiriseDatasets: () => request<{ datasets: unknown[] }>("/api/logirise/datasets"),

  scenarios: () => request<ScenarioList>("/api/scenarios"),
  scenario: (id: string) => request<ScenarioDetail>(`/api/scenarios/${encodeURIComponent(id)}`),
  sources: () => request<Source[]>("/api/sources"),
  evaluationPrecomputed: (id: string) =>
    request<EvaluationPrecomputed>(`/api/evaluations/${encodeURIComponent(id)}`),
  experiences: (id: string) => request<Experience[]>(`/api/experiences?scenario_id=${encodeURIComponent(id)}`),
  research: () => request<ResearchResults>("/api/research/results"),
  chat: (scenario_id: string, message: string) => post<ChatResponse>("/api/chat", { scenario_id, message }),
  agentTurn: (
    scenario_id: string,
    message: string,
    opts?: { session_id?: string | null; confirm_proposal?: boolean; prefer_llm?: boolean },
  ) =>
    post<ChatResponse & { cards?: unknown[]; state?: string; validation?: { ok: boolean; severity?: string }; session_id?: string; pending_proposal?: unknown; context?: Record<string, unknown> }>(
      "/api/agent/turn",
      {
        scenario_id,
        message,
        session_id: opts?.session_id ?? null,
        confirm_proposal: opts?.confirm_proposal ?? false,
        prefer_llm: opts?.prefer_llm ?? true,
      },
    ),
  decide: (scenario_id: string, action: DecisionAction, note: string) =>
    post<DecisionResult>("/api/decisions", { scenario_id, action, note }),
  evaluate: (
    scenario_id: string,
    params?: {
      unload_h?: number;
      unload_night_h?: number | null;
      discharge_positions?: number;
      stagger_min_gap_h?: number | null;
      inventory_safety_stages?: number | null;
      congestion_per_truck_h?: number | null;
      crew_window_start_h?: number | null;
      crew_window_end_h?: number | null;
      crew_window_positions?: number | null;
      profile_id?: string;
    },
  ) => post<EvaluationRun>("/api/evaluations", { scenario_id, ...(params || {}) }),
  observe: (scenario_id: string, text: string, confirm_shift_capacity_reduced: boolean | null) =>
    post<ObservationResult>("/api/observations", { scenario_id, text, confirm_shift_capacity_reduced }),
  sharingPreview: (id: string) =>
    request<SharingPreview>(`/api/sharing/preview?scenario_id=${encodeURIComponent(id)}`, { method: "POST" }),
  criteriaProfiles: () =>
    request<{ classification: string; disclaimer: string; profiles: CriteriaProfile[] }>("/api/criteria/profiles"),
  criteriaRecommend: (scenario_id: string, profile_id: string) =>
    request<{
      scenario_id: string;
      profile_id: string;
      label: string;
      primary_objective: string;
      classification: string;
      proposed_change: Record<string, unknown>;
      case_params: {
        unload_h: number;
        unload_night_h?: number | null;
        discharge_positions?: number;
        stagger_min_gap_h?: number | null;
        inventory_safety_stages?: number | null;
        congestion_per_truck_h?: number | null;
        crew_window_start_h?: number | null;
        crew_window_end_h?: number | null;
        crew_window_positions?: number | null;
      };
      reasoning_steps: string[];
      rationale_style: string;
      note?: string;
    }>(
      `/api/criteria/recommend?scenario_id=${encodeURIComponent(scenario_id)}&profile_id=${encodeURIComponent(profile_id)}`,
    ),
  criteriaCompare: (id: string) =>
    request<CriteriaCompare>(`/api/criteria/compare/${encodeURIComponent(id)}`),
  criteriaCompareLive: (scenario_id: string, profile_ids?: string[], primary_objective_override?: string) =>
    post<CriteriaCompare>("/api/criteria/compare", {
      scenario_id,
      profile_ids,
      primary_objective_override: primary_objective_override || null,
    }),
  predict: (scenario_id: string) =>
    request<{
      module: string;
      n_risks: number;
      top_risk?: { signal?: string; severity?: string; recommended_human_prompt?: string; classification?: string } | null;
      note?: string;
    }>(`/api/predict/${encodeURIComponent(scenario_id)}`),
  engineCapabilities: () => request<{ capabilities: unknown[]; version: string }>("/api/engine/capabilities"),
  engineCompile: (text: string, scenario_id: string) =>
    post<{ status: string; preview?: { title?: string; changes?: unknown[]; assumptions?: string[] }; note?: string }>(
      "/api/engine/compile",
      { text, scenario_id },
    ),
  engineEvaluate: (texts: string[], scenario_id: string) =>
    post<{
      baseline: { metrics: Record<string, number> };
      alternatives: Array<{ name?: string; status: string; economics?: { net_benefit?: number }; after?: Record<string, number> }>;
      combined?: { economics?: { net_benefit?: number }; note?: string } | null;
    }>("/api/engine/evaluate", { texts, scenario_id, include_combined: texts.length >= 2 }),
};
