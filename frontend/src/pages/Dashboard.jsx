import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import SideRail from '../components/SideRail';
import ScoreGauge from '../components/ScoreGauge';
import { SkillChip } from '../components/SkillChip';
import QuestionCard from '../components/QuestionCard';
import { analysisApi, dashboardApi, interviewApi } from '../api/endpoints';

export default function Dashboard() {
  const { resumeId } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [generatingQuestions, setGeneratingQuestions] = useState(false);
  const [targetRole, setTargetRole] = useState('');
  const [error, setError] = useState('');

  async function loadDashboard() {
    try {
      const { data } = await dashboardApi.get(resumeId);
      setData(data);
    } catch (err) {
      setError('Could not load this resume.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resumeId]);

  async function handleAnalyze() {
    setError('');
    setAnalyzing(true);
    try {
      await analysisApi.create(resumeId);
      await loadDashboard();
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed.');
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleGenerateQuestions(e) {
    e.preventDefault();
    if (!targetRole.trim()) return;
    setError('');
    setGeneratingQuestions(true);
    try {
      await interviewApi.create(resumeId, targetRole);
      await loadDashboard();
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not generate questions.');
    } finally {
      setGeneratingQuestions(false);
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-screen bg-ink">
        <SideRail />
        <main className="flex flex-1 items-center justify-center">
          <p className="font-mono text-sm text-paper/40">Loading…</p>
        </main>
      </div>
    );
  }

  const { resume, analysis, interview, meta } = data || {};

  return (
    <div className="flex min-h-screen bg-ink">
      <SideRail />

      <main className="flex-1 overflow-y-auto px-10 py-8">
        <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Resume</p>
        <h1 className="mt-1 font-display text-2xl font-semibold text-paper">{resume?.originalFileName}</h1>

        {error && (
          <p className="mt-4 rounded-md border border-danger/30 bg-danger/10 px-3 py-2 text-sm text-danger">
            {error}
          </p>
        )}

        {/* Analysis section */}
        <section className="mt-8 rounded-xl border border-white/10 bg-inkraised p-6">
          {!meta?.hasAnalysis ? (
            <div className="flex flex-col items-center justify-center gap-3 py-8 text-center">
              <p className="text-paper/60">No analysis yet for this resume.</p>
              <button
                onClick={handleAnalyze}
                disabled={analyzing}
                className="rounded-md bg-signal px-4 py-2 text-sm font-medium text-ink transition-opacity hover:opacity-90 disabled:opacity-50"
              >
                {analyzing ? 'Analyzing…' : 'Run AI analysis'}
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-8 lg:grid-cols-[160px_1fr]">
              <div className="flex justify-center lg:justify-start">
                <ScoreGauge score={analysis.resumeScore} />
              </div>

              <div>
                <p className="text-sm leading-relaxed text-paper/70">{analysis.experienceSummary}</p>

                <div className="mt-5">
                  <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Skills identified</p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {analysis.extractedSkills.map((skill) => (
                      <SkillChip key={skill} label={skill} present />
                    ))}
                  </div>
                </div>

                {analysis.missingSkills?.length > 0 && (
                  <div className="mt-5">
                    <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Suggested learning areas</p>
                    <div className="mt-2 flex flex-wrap gap-2">
                      {analysis.missingSkills.map((skill) => (
                        <SkillChip key={skill} label={skill} present={false} />
                      ))}
                    </div>
                  </div>
                )}

                <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Strengths</p>
                    <ul className="mt-2 list-inside list-disc text-sm text-paper/70">
                      {analysis.strengths.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Suggested improvements</p>
                    <ul className="mt-2 list-inside list-disc text-sm text-paper/70">
                      {analysis.suggestedImprovements.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}
        </section>

        {/* Interview prep section */}
        <section className="mt-6 rounded-xl border border-white/10 bg-inkraised p-6">
          <p className="font-mono text-xs uppercase tracking-wider text-paper/40">Interview prep</p>

          <form onSubmit={handleGenerateQuestions} className="mt-3 flex gap-2">
            <input
              type="text"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              placeholder="Target role, e.g. Frontend Developer"
              className="flex-1 rounded-md border border-white/10 bg-ink px-3 py-2 text-sm text-paper outline-none focus:border-signal"
            />
            <button
              type="submit"
              disabled={generatingQuestions || !meta?.hasAnalysis}
              title={!meta?.hasAnalysis ? 'Run analysis first' : undefined}
              className="rounded-md bg-signal px-4 py-2 text-sm font-medium text-ink transition-opacity hover:opacity-90 disabled:opacity-50"
            >
              {generatingQuestions ? 'Generating…' : 'Generate questions'}
            </button>
          </form>

          {interview && (
            <div className="mt-5 space-y-3">
              <p className="text-sm text-paper/50">
                Prepared for <span className="text-paper">{interview.targetRole}</span>
              </p>
              {interview.questions.map((q, i) => (
                <QuestionCard key={i} question={q} />
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
