"use client";

import { useCallback, useEffect, useState } from "react";
import { api, API_URL } from "@/lib/api";
import type {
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
import CaseWorkbench from "./CaseWorkbench";
import ResearchStrip from "./ResearchStrip";
import FlowGuide from "./FlowGuide";
import { ErrorNote, Panel, Spinner } from "./ui";

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));

export default function Dashboard() {
  const [nonce, setNonce] = useState(0);
  const [scenarioId, setScenarioId] = useState("A_mejora");
  const [juryMode, setJuryMode] = useState(false);

  const [health, setHealth] = useState<Health | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [scenarios, setScenarios] = useState<ScenarioMeta[]>([]);
  const [sources, setSources] = useState<Source[]>([]);
  const [research, setResearch] = useState<ResearchResults | null>(null);
  const [researchError, setResearchError] = useState<string | null>(null);

  const [detail, setDetail] = useState<ScenarioDetail | null>(null);
  const [experiences, setExperiences] = useState<Experience[]>([]);
  const [loadingScenario, setLoadingScenario] = useState(true);
  const [scenarioError, setScenarioError] = useState<string | null>(null);
  const [evalRun, setEvalRun] = useState<EvaluationRun | null>(null);

  const onEvalRun = useCallback((run: EvaluationRun | null) => {
    setEvalRun(run);
  }, []);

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
      .then((s) => alive && setSources(s))
      .catch(() => alive && setSources([]));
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
    Promise.all([api.scenario(scenarioId), api.experiences(scenarioId).catch(() => [] as Experience[])])
      .then(([d, ex]) => {
        if (!alive) return;
        setDetail(d);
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

  return (
    <div className={`flex min-h-screen max-w-[100vw] flex-col ${juryMode ? "jury-mode" : ""}`}>
      <div className="sticky top-0 z-30 shrink-0">
        <Header
          health={health}
          healthError={healthError}
          scenarios={scenarios}
          scenarioId={scenarioId}
          onScenario={setScenarioId}
          onReset={() => setNonce((n) => n + 1)}
          busy={loadingScenario}
          juryMode={juryMode}
          onJuryMode={setJuryMode}
        />
      </div>

      <KpiStrip detail={loadingScenario ? null : detail} evalRun={evalRun} />

      <main className="mx-auto w-full max-w-[980px] flex-1 space-y-5 px-3 py-4 pb-16 sm:px-4">
        <FlowGuide />

        {scenarioError ? (
          <Panel className="items-center justify-center p-6">
            <div className="max-w-md space-y-2 text-center">
              <ErrorNote message={`No se pudo cargar el escenario: ${scenarioError}`} />
              <p className="text-[12px] text-slate-500">
                Verificá que la API esté en <span className="font-mono">{API_URL}</span>.
              </p>
            </div>
          </Panel>
        ) : !detail || loadingScenario ? (
          <Panel className="items-center justify-center py-10">
            <span className="flex items-center gap-2 text-[12px] text-slate-500">
              <Spinner /> Cargando caso…
            </span>
          </Panel>
        ) : (
          <CaseWorkbench
            key={`${scenarioId}-${nonce}`}
            scenarioId={scenarioId}
            detail={detail}
            sources={sources}
            experiences={experiences}
            onEvalRun={onEvalRun}
          />
        )}

        <div id="paso-investigacion">
          {!juryMode && <ResearchStrip data={research} error={researchError} />}
          {juryMode && (
            <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-[11px] text-slate-600">
              Modo jurado: detalle científico colapsado.
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
