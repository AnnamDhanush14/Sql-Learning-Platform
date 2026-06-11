import React from 'react';
import Spinner from '../ui/Spinner';

/**
 * ResultGrid component to render query executions.
 * Features dynamic columns mapping, loading status overlay, empty result messages,
 * horizontal overflow table scrolling, and returned row counts HUD headers.
 */
export default function ResultGrid({
  rows = [],
  columns = [],
  isLoading = false,
  className = '',
}) {
  if (isLoading) {
    return (
      <div className={`flex flex-col items-center justify-center p-8 bg-zinc-950 border border-zinc-800 rounded-lg min-h-[200px] ${className}`}>
        <Spinner size="md" />
        <span className="text-sm font-semibold text-zinc-400 mt-3 animate-pulse">Executing query...</span>
      </div>
    );
  }

  const hasData = rows.length > 0 && columns.length > 0;

  return (
    <div className={`flex flex-col border border-zinc-800 rounded-lg overflow-hidden bg-zinc-950 select-none ${className}`}>
      {/* HUD status */}
      <div className="px-4 py-2 bg-zinc-900 border-b border-zinc-800 flex items-center justify-between text-xs font-semibold text-zinc-400">
        <span>Query Results</span>
        <span>{hasData ? `${rows.length} rows returned` : '0 rows returned'}</span>
      </div>

      {/* Overflow wrapper */}
      <div className="overflow-x-auto w-full max-h-[300px]">
        {hasData ? (
          <table className="w-full text-left border-collapse text-sm text-zinc-300">
            <thead className="sticky top-0 bg-zinc-900/90 backdrop-blur-sm border-b border-zinc-800">
              <tr>
                {columns.map((col) => (
                  <th 
                    key={col} 
                    className="px-4 py-2.5 font-semibold text-xs text-zinc-400 border-r border-zinc-800 last:border-r-0 uppercase tracking-wider select-none"
                  >
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-zinc-800/80">
              {rows.map((row, index) => (
                <tr key={index} className="hover:bg-zinc-900/40 odd:bg-zinc-950 even:bg-zinc-900/10">
                  {columns.map((col) => (
                    <td 
                      key={col} 
                      className="px-4 py-2 border-r border-zinc-800/50 last:border-r-0 font-mono text-xs whitespace-nowrap"
                    >
                      {row[col] !== null && row[col] !== undefined ? String(row[col]) : <span className="text-zinc-600 italic font-sans">null</span>}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          /* Empty state */
          <div className="flex flex-col items-center justify-center p-8 text-center text-zinc-500 min-h-[150px]">
            <svg className="w-8 h-8 text-zinc-600 mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 5.25h16.5m-16.5 4.5h16.5m-16.5 4.5h16.5m-16.5 4.5h16.5" />
            </svg>
            <p className="text-sm font-semibold">No data returned</p>
            <p className="text-xs text-zinc-600 mt-1 font-sans">Run a SELECT query to see results here.</p>
          </div>
        )}
      </div>
    </div>
  );
}
