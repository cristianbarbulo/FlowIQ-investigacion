export type DataClass =
  | "REAL_PUBLIC"
  | "SIMULATED"
  | "ASSUMPTION"
  | "DERIVED"
  | "VALIDATED_EXPERIMENTAL";

export interface Health {
  status: string;
  engine: string;
  optimizer: string;
  llm_required: boolean;
  bundle: boolean;
  memory?: string;
  mode_label?: string;
  llm_provider?: {
    openai: boolean;
    anthropic: boolean;
    mode: string;
    note?: string;
  };
}

export interface ScenarioMeta {
  id: string;
  title: string;
  lab_scenario_id: number;
  family: string;
  mechanism: string;
  description: string;
  expected_behavior: string;
  has_precomputed: boolean;
  classification: string | null;
}

export interface ScenarioList {
  version: string;
  note: string;
  scenarios: ScenarioMeta[];
}

export interface Source {
  source_id: string;
  name: string;
  kind: string;
  status: string;
  last_update: string;
  n_records: number;
  provenance: string;
  classification: string;
  note: string;
}

export interface Belief {
  unload_h: number;
  unload_night_h?: number | null;
}

export interface Opportunity {
  problem: string;
  parameter: string;
  source: string;
  deviation: number;
  hypotheses: string[];
  related_experiences: string[];
  context_diffs: string[];
  missing_info: string[];
  proposed_change: { unload_h?: number; unload_night_h?: number | null; reason?: string };
  uncertainty: string;
  impact_estimate_usd: number;
  implement_cost_usd: number;
  validation_state: string;
  applicability: string;
  classification: string;
  score_performance: number | null;
  score_opportunity: number;
  score_confidence: number;
  reasons: string[];
}

export interface UnloadEvent {
  t_start: number;
  t_end: number;
  duration_h: number;
  pad_id: number;
  trucks_at_pad: number;
  delivered_t: number;
  believed_unload_h: number;
}

export interface RunMetrics {
  cost_usd: number;
  cost_with_pending_usd: number;
  cost_after_intervention_usd?: number;
  pending_penalty_usd?: number;
  cost_prospective_usd?: number;
  replay_mode?: string;
  t_change?: number;
  stages_done: number;
  stages_pending: number;
  set_idle_h: number;
  set_interrupt_h: number;
  truck_wait_h?: number;
  mean_obs_unload_h: number;
  inadmissible: number;
  mass_error_t: number;
  deliveries: number;
  solver_calls: number;
  solver_optimal: number;
  solver_feasible: number;
  solver_fallback: number;
  last_solver_status: string;
  horizon_h: number;
}

export interface Economics {
  cost_original: number;
  cost_alternative: number;
  implement_cost: number;
  gross_saving: number;
  net_benefit: number;
  classification: string;
  replay_mode?: string;
  t_change?: number;
}

export interface Score {
  score: number;
  status: string;
  components: Record<string, number>;
  weights: Record<string, number>;
  formula: string;
}

export interface Experience {
  id: string;
  decision: string;
  material: string;
  applicable: boolean;
  reason: string;
  tags: string[];
}

export interface EvidenceQuality {
  score: number;
  coverage: number;
  vigency: number;
  comparability: number;
  n_obs: number;
  note: string;
}

export interface SolverInfo {
  name: string;
  calls_before: number;
  calls_after: number;
  last_status_after?: string;
  status_before?: string;
  status_after?: string;
  note?: string;
}

export interface ScenarioDetail {
  demo_id: string;
  lab_scenario_id: number;
  family: string;
  mechanism: string;
  classification_env: string;
  belief_before: Belief;
  belief_after: Belief;
  opportunity: Opportunity;
  unload_events_sample: UnloadEvent[];
  n_unload_events_as_of_tdiag: number;
  before: RunMetrics;
  after: RunMetrics;
  economics: Economics;
  score_before: Score;
  score_after: Score;
  evidence_quality: EvidenceQuality;
  experiences: Experience[];
  solver: SolverInfo;
  evaluation_horizon?: string;
  economics_claim_source?: string;
  historical_retrospective_available?: boolean;
  historical_retrospective_note?: string;
}

export interface EvaluationPrecomputed {
  scenario_id: string;
  before: RunMetrics;
  after: RunMetrics;
  economics: Economics;
  score_before: Score;
  score_after: Score;
  solver: SolverInfo;
  source: string;
}

export interface EvaluationRun {
  run_id: string;
  scenario_id: string;
  belief_before: Belief;
  belief_after: Belief;
  before: RunMetrics;
  after: RunMetrics;
  economics: Economics;
  solver: SolverInfo;
  provenance: string;
  evaluation_mode?: string;
  t_change?: number;
  audit?: Record<string, unknown>;
}

export type DecisionAction = "approve_experimental" | "reject" | "request_info" | "keep_model";

export interface DecisionResult {
  decision_id: string;
  scenario_id: string;
  action: DecisionAction;
  note: string;
  industrial_effect: string;
  message: string;
}

export interface ChatResponse {
  mode: string;
  tools_used: string[];
  answer: string;
  refs: Record<string, string>;
}

export interface ObservationResult {
  observation_id: string;
  scenario_id: string;
  raw_text: string;
  fields: { shift_capacity_reduced: boolean | null };
  status: string;
  note: string;
}

export interface ResearchRow {
  split: string;
  method: string;
  ref: string;
  n: string;
  median_cost: string;
  mean_delta_vs_ref: string;
  median_delta_vs_ref: string;
  pct_vs_ref_median: string;
  boot_mean_lo: string;
  boot_mean_hi: string;
  false_positive_rate: string;
  detect_ok_rate: string;
  inadmissible_total: string;
  mean_solver_calls: string;
  mean_solver_optimal: string;
}

export interface ResearchResults {
  summary_eval: ResearchRow[];
  verdict: {
    protocol: string;
    optimizer: string;
    total_solver_calls: number;
    reference_selected_on_dev: string;
    E_pct_vs_ref_eval: number;
    E_boot_mean: [number, number];
    E_false_positive_rate_eval: number;
    E_detect_ok_rate_eval: number;
    D_false_positive_rate_eval: number;
    criteria_economic_5pct: boolean;
    criteria_fp_controlled: boolean;
    human_productivity_30pct: string;
  };
  calibration: {
    arena_p50_tn_per_stage: number;
    n_calibration: number;
    sha256: string;
    classification: string;
    limitation: string[];
  };
  charts: string[];
}

export interface SharingPreview {
  private_fields_excluded: string[];
  authorized_fields: string[];
  status: string;
  note: string;
}

export interface CriteriaProfile {
  profile_id: string;
  label: string;
  classification: string;
  disclaimer: string;
  primary_objective: string;
  weight_continuity: number;
  weight_cost: number;
  weight_compliance: number;
  min_deviation_to_act: number;
  prefer_abstention_when_uncertain: boolean;
  allow_night_model: boolean;
  use_memory: boolean;
  use_applicability_filter: boolean;
  hypothesis_bias: string;
  rationale_style: string;
}

export interface CriteriaRun {
  profile_id: string;
  label: string;
  classification_profile: string;
  disclaimer: string;
  opportunity: Opportunity;
  reasoning: {
    shared_inputs: Record<string, unknown>;
    criterion: {
      primary_objective: string;
      weights: { continuity: number; cost: number; compliance: number };
      min_deviation_to_act: number;
      hypothesis_bias: string;
      use_memory: boolean;
      use_applicability_filter: boolean;
      allow_night_model: boolean;
    };
    hard_constraints: Record<string, unknown>;
    steps: string[];
    proposed_strategy: Record<string, unknown>;
    classification: string;
    hypotheses: string[];
    rationale_style: string;
  };
  belief_after: Belief;
  metrics: RunMetrics;
  score: {
    utility_under_profile: number;
    continuity: number;
    cost_score: number;
    compliance: number;
    constraints_ok: boolean;
    inadmissible: number;
    primary_objective: string;
    note: string;
  };
  new_knowledge: {
    positive: boolean;
    negative_or_abstention: boolean;
    strategy: unknown;
  };
  stops_being_applicable_when: string[];
}

export interface CriteriaCompare {
  demo_id: string;
  lab_scenario_id: number;
  family: string;
  shared_observation_n: number;
  optimizer: string;
  profiles: CriteriaProfile[];
  runs: CriteriaRun[];
  comparison: {
    shared_information: Record<string, unknown>;
    best_by_cost: string | null;
    best_by_continuity: string | null;
    tradeoffs: Array<{
      type: string;
      best_cost_profile: string;
      best_continuity_profile: string;
      message: string;
    }>;
    recommend_investigate: {
      profile_id: string;
      reason: string;
      cost_with_pending_usd: number;
      can_be_superseded: boolean;
      note: string;
    } | null;
    collective_memory_candidates: Array<{
      experience_draft_id: string;
      profile_id: string;
      decision: unknown;
      outcome_cost: number;
      constraints_ok: boolean;
      evidence_level: string;
      version_tag: string;
    }>;
    supersession_policy: string;
    no_engineer_ranking: boolean;
  };
  future_decision_potential: {
    baseline_cost: number;
    best_strategy_cost: number;
    potential_improvement_usd: number;
    potential_improvement_pct: number;
    classification: string;
  };
  answers: {
    "1_shared_information": Record<string, unknown>;
    "2_different_criteria": Array<{
      profile_id: string;
      objective: string;
      weights: { continuity: number; cost: number; compliance: number };
      threshold: number;
    }>;
    "3_strategies": Array<{ profile_id: string; strategy: unknown }>;
    "4_results": Array<Record<string, unknown>>;
    "5_constraints": Array<Record<string, unknown>>;
    "6_new_knowledge": Array<{
      profile_id: string;
      positive: boolean;
      negative_or_abstention: boolean;
      strategy: unknown;
    }>;
    "7_worth_investigating": {
      profile_id: string;
      reason: string;
      cost_with_pending_usd?: number;
    } | null;
    "8_stops_applicable": Array<{ profile_id: string; when: string[] }>;
    "9_future_improvement": Record<string, unknown>;
    "10_collective_memory": Array<{
      experience_draft_id: string;
      profile_id: string;
      decision: unknown;
      outcome_cost: number;
      constraints_ok: boolean;
      evidence_level: string;
      version_tag: string;
    }>;
  };
}
