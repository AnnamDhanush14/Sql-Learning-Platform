import React, { useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useLevelDetail } from '../hooks/levels/useLevels';
import { useExecuteQuery, useSubmitSolution } from '../hooks/sandbox/useSandbox';
import { useProgress } from '../hooks/progress/useProgress';
import { PATHS } from '../routes/paths';
import SQLEditor from '../components/sandbox/SQLEditor';
import ResultGrid from '../components/sandbox/ResultGrid';
import HintModal from '../components/sandbox/HintModal';
import { SectionLoader } from '../components/ui/PageLoader';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Modal from '../components/ui/Modal';

const DIFF_COLORS = {
  beginner: 'success',
  intermediate: 'warning',
  advanced: 'danger',
  expert: 'neutral',
};

function SchemaAccordion({ schema }) {
  const [open, setOpen] = useState(null);
  if (!schema) return null;
  const tables = Array.isArray(schema) ? schema : Object.entries(schema).map(([name, cols]) => ({ name, columns: cols }));

  return (
    <div className="space-y-1">
      {tables.map((table) => (
        <div key={table.name} className="rounded-lg border border-zinc-800/60 overflow-hidden">
          <button
            onClick={() => setOpen(open === table.name ? null : table.name)}
            className="w-full flex items-center justify-between px-3 py-2.5 bg-zinc-900/60 text-sm font-mono text-zinc-300 hover:bg-zinc-800/60 transition-colors"
          >
            <span>📋 {table.name}</span>
            <svg className={`w-4 h-4 transition-transform ${open === table.name ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>
          {open === table.name && (
            <div className="px-3 py-2 bg-zinc-950/50 divide-y divide-zinc-800/30">
              {(table.columns || []).map((col) => (
                <div key={typeof col === 'string' ? col : col.name} className="py-1.5 flex items-center gap-2 text-xs font-mono">
                  <span className="text-zinc-400">{typeof col === 'string' ? col : col.name}</span>
                  {col.type && <span className="text-zinc-600">{col.type}</span>}
                  {col.primary_key && <span className="text-amber-500 text-[10px]">PK</span>}
                  {col.foreign_key && <span className="text-blue-400 text-[10px]">FK</span>}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

function SuccessModal({ isOpen, onClose, reward, onNextLevel }) {
  return (
    <Modal isOpen={isOpen} onClose={onClose} title="" size="sm">
      <div className="text-center py-4">
        <div className="text-5xl mb-4 animate-bounce">🎉</div>
        <h2 className="text-xl font-display font-bold text-zinc-100 mb-2">Level Complete!</h2>
        <p className="text-sm text-zinc-400 mb-6">Outstanding SQL work. Keep that streak alive!</p>
        <div className="flex justify-center gap-6 mb-6">
          {reward?.xp_earned && (
            <div className="text-center">
              <p className="text-2xl font-bold text-emerald-400">+{reward.xp_earned}</p>
              <p className="text-xs text-zinc-500">XP Earned</p>
            </div>
          )}
          {reward?.coins_earned && (
            <div className="text-center">
              <p className="text-2xl font-bold text-amber-400">+{reward.coins_earned}</p>
              <p className="text-xs text-zinc-500">Coins</p>
            </div>
          )}
        </div>
        <div className="flex gap-3">
          <Button variant="outline" onClick={onClose} fullWidth>Stay Here</Button>
          <Button onClick={onNextLevel} fullWidth>Next Level →</Button>
        </div>
      </div>
    </Modal>
  );
}

export default function LevelDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data: level, isLoading } = useLevelDetail(id);
  const { data: progress } = useProgress();

  const executeMutation = useExecuteQuery();
  const submitMutation = useSubmitSolution();

  const [sql, setSql] = useState('');
  const [result, setResult] = useState(null);
  const [submitError, setSubmitError] = useState('');
  const [showHints, setShowHints] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [reward, setReward] = useState(null);

  const handleExecute = useCallback(async () => {
    if (!sql.trim()) return;
    setSubmitError('');
    try {
      const res = await executeMutation.mutateAsync({ sql_query: sql, level_id: id });
      setResult(res);
    } catch (err) {
      setResult({ error: err.response?.data?.error?.message || 'Execution failed' });
    }
  }, [sql, id, executeMutation]);

  const handleSubmit = useCallback(async () => {
    if (!sql.trim()) return;
    setSubmitError('');
    try {
      const res = await submitMutation.mutateAsync({ sql_query: sql, level_id: id });
      if (res.is_correct) {
        setReward(res.reward);
        setShowSuccess(true);
      } else {
        setSubmitError(res.feedback || 'Your answer is incorrect. Check your query and try again.');
      }
    } catch (err) {
      setSubmitError(err.response?.data?.error?.message || 'Submission failed');
    }
  }, [sql, id, submitMutation]);

  const handleNextLevel = () => {
    const nextId = parseInt(id) + 1;
    navigate(PATHS.levelDetail(nextId));
    setShowSuccess(false);
  };

  if (isLoading) return <SectionLoader />;
  if (!level) return (
    <div className="text-center py-20 text-zinc-500">
      <p className="text-4xl mb-3">🔍</p>
      <p>Level not found.</p>
      <Button variant="ghost" className="mt-4" onClick={() => navigate(PATHS.levels)}>← Back to Levels</Button>
    </div>
  );

  const schema = level.schema || level.database_schema;
  const unlockedHintTiers = progress?.unlocked_hints?.[id] || [];

  return (
    <div className="h-full max-w-7xl mx-auto">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 mb-4 text-sm">
        <button onClick={() => navigate(PATHS.levels)} className="text-zinc-500 hover:text-zinc-300 transition-colors">
          Levels
        </button>
        <span className="text-zinc-700">/</span>
        <span className="text-zinc-400">Level {id}</span>
        <span className="text-zinc-700">·</span>
        <Badge variant={DIFF_COLORS[level.difficulty] || 'neutral'}>{level.difficulty}</Badge>
        {level.is_boss && <Badge variant="info">⚔️ Boss</Badge>}
      </div>

      {/* Split pane: left=context, right=IDE */}
      <div className="grid lg:grid-cols-[380px_1fr] gap-4 h-[calc(100vh-220px)] min-h-[500px]">
        {/* Left: Context Panel */}
        <div className="flex flex-col gap-4 overflow-y-auto scrollbar-thin scrollbar-thumb-zinc-700 pr-1">
          {/* Level info */}
          <div className="p-5 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
            <h1 className="text-lg font-display font-bold text-zinc-100 mb-2">{level.title}</h1>
            {level.scenario && (
              <div className="mb-3 p-3 rounded-lg bg-violet-900/20 border border-violet-700/30">
                <p className="text-xs text-violet-400 font-medium mb-1">📖 Scenario</p>
                <p className="text-sm text-zinc-300 leading-relaxed">{level.scenario}</p>
              </div>
            )}
            <p className="text-sm text-zinc-400 leading-relaxed">{level.instructions || level.description}</p>
          </div>

          {/* Schema Accordion */}
          {schema && (
            <div>
              <h3 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-2">📊 Database Schema</h3>
              <SchemaAccordion schema={schema} />
            </div>
          )}

          {/* Hint button */}
          <div>
            <Button
              variant="outline"
              fullWidth
              onClick={() => setShowHints(true)}
            >
              💡 Get a Hint
            </Button>
            <p className="text-xs text-zinc-600 text-center mt-1">
              Hints cost coins. Use wisely!
            </p>
          </div>
        </div>

        {/* Right: IDE Workspace */}
        <div className="flex flex-col gap-4 min-h-0">
          {/* SQL Editor */}
          <div className="flex-1 min-h-0">
            <SQLEditor
              value={sql}
              onChange={setSql}
              readOnly={false}
              height="100%"
            />
          </div>

          {/* Action bar */}
          <div className="flex items-center gap-3">
            <Button
              variant="secondary"
              onClick={handleExecute}
              isLoading={executeMutation.isPending}
              disabled={!sql.trim()}
            >
              ▶ Execute
            </Button>
            <Button
              onClick={handleSubmit}
              isLoading={submitMutation.isPending}
              disabled={!sql.trim()}
            >
              ✓ Submit Answer
            </Button>

            {submitError && (
              <div className="flex-1 p-2 rounded-lg bg-red-900/20 border border-red-500/30">
                <p className="text-xs text-red-400">{submitError}</p>
              </div>
            )}
          </div>

          {/* Result Grid */}
          {result && (
            <div className="flex-shrink-0 h-48 overflow-hidden rounded-xl border border-zinc-800/60">
              <ResultGrid
                rows={result.rows || []}
                columns={result.columns || []}
                isLoading={false}
              />
            </div>
          )}
        </div>
      </div>

      {/* Hint Modal */}
      <HintModal
        isOpen={showHints}
        onClose={() => setShowHints(false)}
        levelId={parseInt(id)}
        availableTiers={level.hint_count || 3}
        unlockedTiers={unlockedHintTiers}
        onRevealHint={(tier) => {
          console.log('Revealing hint tier', tier);
          setShowHints(false);
        }}
      />

      {/* Success Modal */}
      <SuccessModal
        isOpen={showSuccess}
        onClose={() => setShowSuccess(false)}
        reward={reward}
        onNextLevel={handleNextLevel}
      />
    </div>
  );
}
