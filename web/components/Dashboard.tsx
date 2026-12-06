"use client";

import { useCallback, useEffect, useState } from "react";
import { api, API_URL } from "@/lib/api";
import type {
  DecisionAction,
  DecisionResult,
  EvaluationPrecomputed,
  EvaluationRun,
  Experience,
  Health,
  ResearchResults,
  ScenarioDetail,
  ScenarioMeta,
  Source,
} from "@/lib/types";
import Header from "./Header";
import KpiStrip from "./KpiStrip";
import SourcesPanel from "./SourcesPanel";
import OpportunityPanel from "./OpportunityPanel";
import AssistantPanel from "./AssistantPanel";
import ResearchStrip from "./ResearchStrip";
import CriteriaComparator from "./CriteriaComparator";
import { ErrorNote, Panel, Spinner } from "./ui";

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));

export default function Dashboard() {
  const [nonce, setNonce] = useState(0);
  const [scenarioId, setScenarioId] = useState("A_mejora");

  const [health, setHealth] = useState<Health | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioMeta[]>([]);
  const [sources, setSources] = useState<Source[]>([]);
  const [sourcesError, setSourcesError] = useState<string | null>(null);
  const [research, setResearch] = useState<ResearchResults | null>(null);
  const [researchError, setResearchError] = useState<string | null>(null);

  const [detail, setDetail] = useState<ScenarioDetail | null>(null);
  const [evalPre, setEvalPre] = useState<EvaluationPrecomputed | null>(null);
  const [experiences, setExperiences] = useState<Experience[]>([]);
  const [loadingScenario, setLoadingScenario] = useState(true);
  const [scenarioError, setScenarioError] = useState<string | null>(null);

  const [evalRun, setEvalRun] = useState<EvaluationRun | null>(null);
  const [evalLoading, setEvalLoading] = useState(false);
  const [evalError, setEvalError] = useState<string | null>(null);
  const [decisions, setDecisions] = useState<DecisionResult[]>([]);
  const [decisionLoading, setDecisionLoading] = useState<DecisionAction | null>(null);
  const [decisionError, setDecisionError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    setHealth(null);
    setHealthError(null);
    api
      .health()
      .then((h) => alive && setHealth(h))
      .catch((e) => alive && setHealthError(msg(e)));
    api
      .scenarios()
      .then((s) => alive && setScenarios(s.scenarios))
      .catch(() => alive && setScenarios([]));
    api
      .sources()
      .then((s) => {
        if (!alive) return;
        setSources(s);
        setSourcesError(null);
      })
      .catch((e) => alive && setSourcesError(msg(e)));
    api
      .research()
      .then((r) => {
        if (!alive) return;
        setResearch(r);
        setResearchError(null);
      })
      .catch((e) => alive && setResearchError(msg(e)));
    return () => {
      alive = false;
    };
  }, [nonce]);

  useEffect(() => {
    let alive = true;
    setLoadingScenario(true);
    setScenarioError(null);
    setEvalRun(null);
    setEvalError(null);
    setDecisions([]);
    setDecisionError(null);
    Promise.all([
      api.scenario(scenarioId),
      api.evaluationPrecomputed(scenarioId).catch(() => null),
      api.experiences(scenarioId).catch(() => [] as Experience[]),
    ])
      .then(([d, ev, ex]) => {
        if (!alive) return;
        setDetail(d);
        setEvalPre(ev);
        setExperiences(ex);
      })
      .catch((e) => {
        if (!alive) return;
        setDetail(null);
        setScenarioError(msg(e));
      })
      .finally(() => alive && setLoadingScenario(false));
    return () => {
      alive = false;
    };
  }, [scenarioId, nonce]);

  const evaluate = useCallback(
    async (unloadH: number | undefined, unloadNightH: number | null | undefined) => {
      setEvalLoading(true);
      setEvalError(null);
      try {
        setEvalRun(await api.evaluate(scenarioId, unloadH, unloadNightH));
      } catch (e) {
        setEvalError(msg(e));
      } finally {
        setEvalLoading(false);
      }
    },
    [scenarioId],
  );

  const decide = useCallback(
    async (action: DecisionAction, note: string) => {
      setDecisionLoading(action);
      setDecisionError(null);
      try {
        const r = await api.decide(scenarioId, action, note);
        setDecisions((d) => [...d, r]);
      } catch (e) {
        setDecisionError(msg(e));
      } finally {
        setDecisionLoading(null);
      }
    },
    [scenarioId],
  );

  const meta = scenarios.find((s) => s.id === scenarioId);
  const panelKey = `${scenarioId}-${nonce}`;

  return (
    <div className="flex h-screen min-w-[1200px] flex-col overflow-hidden">
      <Header
        health={health}
        healthError={healthError}
        scenarios={scenarios}
        scenarioId={scenarioId}
        onScenario={setScenarioId}
        onReset={() => setNonce((n) => n + 1)}
        busy={loadingScenario || evalLoading}
      />
      <KpiStrip detail={loadingScenario ? null : detail} evalRun={evalRun} />

      <main className="grid min-h-0 flex-1 grid-cols-[23fr_49fr_28fr] gap-2 p-2 px-3">
        <SourcesPanel sources={sources} sourcesError={sourcesError} meta={meta} detail={detail} />

        {scenarioError ? (
          <Panel className="col-span-2 h-full items-center justify-center p-6">
            <div className="max-w-md space-y-2 text-center">
              <ErrorNote message={`No se pudo cargar el escenario ${scenarioId}: ${scenarioError}`} />
              <p className="text-[12px] text-slate-500">
                Verificá que la API esté corriendo en <span className="font-mono">{API_URL}</span>.
              </p>
            </div>
          </Panel>
        ) : !detail || loadingScenario ? (
          <Panel className="col-span-2 h-full items-center justify-center">
            <span className="flex items-center gap-2 text-[12px] text-slate-500">
              <Spinner /> Cargando escenario…
            </span>
          </Panel>
        ) : (
          <>
            <OpportunityPanel
              key={panelKey}
              detail={detail}
              evalPre={evalPre}
              experiences={experiences}
              evalRun={evalRun}
              evalLoading={evalLoading}
              evalError={evalError}
              onEvaluate={evaluate}
              decisions={decisions}
              decisionLoading={decisionLoading}
              decisionError={decisionError}
              onDecide={decide}
            />
            <AssistantPanel key={`a-${panelKey}`} scenarioId={scenarioId} detail={detail} decisions={decisions} />
          </>
        )}
      </main>

      <CriteriaComparator key={`crit-${scenarioId}-${nonce}`} scenarioId={scenarioId} />
      <ResearchStrip data={research} error={researchError} />
    </div>
  );
}
