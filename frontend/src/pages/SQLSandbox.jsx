import React, { useState, useCallback } from 'react';
import SQLEditor from '../components/sandbox/SQLEditor';
import ResultGrid from '../components/sandbox/ResultGrid';
import { useExecuteQuery } from '../hooks/sandbox/useSandbox';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const SAMPLE_SCHEMAS = [
  {
    name: 'players',
    columns: ['id INT PK', 'player_name VARCHAR', 'level INT', 'xp_points INT', 'created_at TIMESTAMP'],
  },
  {
    name: 'quests',
    columns: ['id INT PK', 'title VARCHAR', 'difficulty VARCHAR', 'xp_reward INT', 'coin_reward INT'],
  },
  {
    name: 'submissions',
    columns: ['id INT PK', 'player_id INT FK', 'quest_id INT FK', 'sql_query TEXT', 'is_correct BOOL', 'submitted_at TIMESTAMP'],
  },
];

const STARTER_SQL = `-- Welcome to the SQL Sandbox!
-- You have a full SQL environment to experiment in.
-- Try the sample schema below or write your own queries.

SELECT player_name, level, xp_points
FROM players
ORDER BY xp_points DESC
LIMIT 5;`;

export default function SQLSandbox() {
  const [sql, setSql] = useState(STARTER_SQL);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [history, setHistory] = useState([]);
  const [showSchema, setShowSchema] = useState(true);

  const executeMutation = useExecuteQuery();

  const handleExecute = useCallback(async () => {
    if (!sql.trim()) return;
    setError('');
    setResult(null);
    try {
      const res = await executeMutation.mutateAsync({ sql_query: sql });
      setResult(res);
      setHistory((prev) => [
        { sql: sql.trim().slice(0, 80) + (sql.length > 80 ? '…' : ''), timestamp: new Date() },
        ...prev.slice(0, 9),
      ]);
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Query execution failed');
    }
  }, [sql, executeMutation]);

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      handleExecute();
    }
  };

  return (
    <div className="max-w-7xl mx-auto h-full space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-display font-bold text-zinc-100">SQL Sandbox</h1>
          <p className="text-sm text-zinc-500 mt-1">Free practice environment · Ctrl+Enter to execute</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowSchema(!showSchema)}
            className="px-3 py-1.5 text-xs rounded-lg border border-zinc-700 text-zinc-400 hover:text-zinc-200 hover:border-zinc-600 transition-colors"
          >
            {showSchema ? 'Hide' : 'Show'} Schema
          </button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => { setSql(STARTER_SQL); setResult(null); setError(''); }}
          >
            Reset
          </Button>
        </div>
      </div>

      {/* Main split */}
      <div className="grid lg:grid-cols-[280px_1fr] gap-4 h-[calc(100vh-200px)] min-h-[500px]">
        {/* Schema sidebar */}
        {showSchema && (
          <div className="overflow-y-auto space-y-4 scrollbar-thin scrollbar-thumb-zinc-700">
            <div>
              <h3 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-3">Sample Schema</h3>
              {SAMPLE_SCHEMAS.map((table) => (
                <div key={table.name} className="mb-2 rounded-lg border border-zinc-800 overflow-hidden">
                  <div className="px-3 py-2 bg-zinc-900/80 font-mono text-sm text-zinc-300">
                    📋 {table.name}
                  </div>
                  <div className="px-3 py-2 bg-zinc-950/50 space-y-1">
                    {table.columns.map((col) => (
                      <p key={col} className="text-xs font-mono text-zinc-500">{col}</p>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Query history */}
            {history.length > 0 && (
              <div>
                <h3 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider mb-3">Recent Queries</h3>
                <div className="space-y-1">
                  {history.map((h, i) => (
                    <button
                      key={i}
                      onClick={() => setSql(h.sql)}
                      className="w-full text-left px-3 py-2 rounded-lg bg-zinc-900/40 border border-zinc-800/40 hover:border-zinc-700 transition-colors"
                    >
                      <p className="text-xs font-mono text-zinc-400 truncate">{h.sql}</p>
                      <p className="text-[10px] text-zinc-600 mt-0.5">{h.timestamp.toLocaleTimeString()}</p>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Editor + Results */}
        <div className="flex flex-col gap-4 min-h-0" onKeyDown={handleKeyDown}>
          {/* Editor */}
          <div className="flex-1 min-h-0 rounded-xl overflow-hidden border border-zinc-800/60">
            <SQLEditor
              value={sql}
              onChange={setSql}
              height="100%"
              readOnly={false}
            />
          </div>

          {/* Execution controls */}
          <div className="flex items-center gap-3 flex-shrink-0">
            <Button
              onClick={handleExecute}
              isLoading={executeMutation.isPending}
              disabled={!sql.trim()}
            >
              ▶ Execute Query
            </Button>
            <Button variant="outline" onClick={() => { setResult(null); setError(''); }}>
              Clear Results
            </Button>
            {result?.execution_time_ms && (
              <Badge variant="success">⚡ {result.execution_time_ms}ms</Badge>
            )}
          </div>

          {/* Error */}
          {error && (
            <div className="p-3 rounded-lg bg-red-900/20 border border-red-500/30 flex-shrink-0">
              <p className="text-xs text-red-400 font-mono">{error}</p>
            </div>
          )}

          {/* Results */}
          {result && (
            <div className="flex-shrink-0 h-52 overflow-hidden rounded-xl border border-zinc-800/60">
              <ResultGrid
                rows={result.rows || []}
                columns={result.columns || []}
                isLoading={false}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
