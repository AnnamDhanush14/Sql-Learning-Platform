import React, { useState } from 'react';
import { useLeaderboard } from '../hooks/leaderboards/useLeaderboard';
import { useAuthStore } from '../store/authStore';
import { SectionLoader } from '../components/ui/PageLoader';

const TABS = [
  { slug: 'global', label: 'Global', icon: '🌍' },
  { slug: 'weekly', label: 'This Week', icon: '📅' },
  { slug: 'monthly', label: 'This Month', icon: '🗓️' },
];

const RANK_COLORS = [
  'text-amber-400 bg-amber-500/10 border-amber-500/30',     // 1st
  'text-zinc-300 bg-zinc-500/10 border-zinc-500/30',        // 2nd
  'text-orange-400 bg-orange-500/10 border-orange-500/30',  // 3rd
];

const TROPHIES = ['🥇', '🥈', '🥉'];

function Podium({ entries }) {
  if (!entries || entries.length < 3) return null;
  const [second, first, third] = [entries[1], entries[0], entries[2]];
  const podiumOrder = [second, first, third];
  const podiumHeights = ['h-20', 'h-28', 'h-16'];

  return (
    <div className="flex items-end justify-center gap-2 mb-8 px-4">
      {podiumOrder.map((entry, i) => {
        const rank = i === 1 ? 1 : i === 0 ? 2 : 3;
        return (
          <div key={entry?.user_id || i} className="flex flex-col items-center gap-2 flex-1 max-w-[140px]">
            <div className="text-3xl">{TROPHIES[rank - 1]}</div>
            <div className="w-12 h-12 rounded-full bg-gradient-to-br from-zinc-600 to-zinc-800 border-2 border-zinc-600 flex items-center justify-center text-lg font-bold text-zinc-200">
              {(entry?.username || '?')[0].toUpperCase()}
            </div>
            <p className="text-xs font-semibold text-zinc-300 text-center truncate w-full px-1">
              {entry?.username}
            </p>
            <p className="text-xs text-emerald-400 font-mono">{(entry?.score || 0).toLocaleString()}</p>
            <div className={`w-full rounded-t-lg bg-gradient-to-t ${rank === 1 ? 'from-amber-900/40 to-amber-800/20 border border-amber-700/40' : 'from-zinc-800/60 to-zinc-700/30 border border-zinc-700/40'} ${podiumHeights[i]}`} />
          </div>
        );
      })}
    </div>
  );
}

function RankChange({ change }) {
  if (!change || change === 0) return <span className="text-zinc-600 text-xs">—</span>;
  return change > 0 ? (
    <span className="text-emerald-400 text-xs flex items-center gap-0.5">
      ↑ {change}
    </span>
  ) : (
    <span className="text-red-400 text-xs flex items-center gap-0.5">
      ↓ {Math.abs(change)}
    </span>
  );
}

export default function Leaderboards() {
  const [activeTab, setActiveTab] = useState('global');
  const { data, isLoading } = useLeaderboard(activeTab);
  const user = useAuthStore((s) => s.user);

  const entries = Array.isArray(data) ? data : data?.results || [];
  const currentUserEntry = entries.find((e) => e.username === user?.username);
  const top3 = entries.slice(0, 3);
  const rest = entries.slice(3);

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-zinc-100">Leaderboards</h1>
        <p className="text-sm text-zinc-500 mt-1">Compete with SQL learners worldwide</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 p-1 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
        {TABS.map((tab) => (
          <button
            key={tab.slug}
            onClick={() => setActiveTab(tab.slug)}
            className={`
              flex-1 flex items-center justify-center gap-2 py-2 rounded-lg text-sm font-medium transition-all
              ${activeTab === tab.slug
                ? 'bg-brand-emerald text-white shadow-md'
                : 'text-zinc-400 hover:text-zinc-200'
              }
            `}
          >
            <span>{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>

      {isLoading ? <SectionLoader /> : (
        <>
          {/* Podium */}
          {top3.length >= 3 && <Podium entries={top3} />}

          {/* Leaderboard table */}
          <div className="rounded-2xl border border-zinc-800/60 overflow-hidden">
            <div className="bg-zinc-900/80 px-4 py-3 grid grid-cols-[40px_1fr_80px_60px] gap-4 text-xs font-semibold text-zinc-500 uppercase tracking-wider">
              <span>Rank</span>
              <span>Player</span>
              <span className="text-right">Score</span>
              <span className="text-right">Change</span>
            </div>
            <div className="divide-y divide-zinc-800/40">
              {entries.map((entry, i) => {
                const rank = entry.rank || i + 1;
                const isCurrentUser = entry.username === user?.username;
                return (
                  <div
                    key={entry.user_id || i}
                    className={`
                      grid grid-cols-[40px_1fr_80px_60px] gap-4 px-4 py-3.5 items-center transition-colors
                      ${isCurrentUser ? 'bg-emerald-900/10 border-l-2 border-emerald-500/50' : 'hover:bg-zinc-800/30'}
                    `}
                  >
                    {/* Rank */}
                    <div className={`
                      w-7 h-7 rounded-full border flex items-center justify-center text-xs font-bold
                      ${rank <= 3 ? RANK_COLORS[rank - 1] : 'border-zinc-700/40 text-zinc-500'}
                    `}>
                      {rank <= 3 ? TROPHIES[rank - 1] : rank}
                    </div>

                    {/* Player */}
                    <div className="flex items-center gap-2 min-w-0">
                      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-emerald-600/40 to-teal-700/40 border border-emerald-700/30 flex items-center justify-center text-xs font-bold text-emerald-300 flex-shrink-0">
                        {entry.username?.[0]?.toUpperCase() || '?'}
                      </div>
                      <div className="min-w-0">
                        <p className={`text-sm font-medium truncate ${isCurrentUser ? 'text-emerald-300' : 'text-zinc-200'}`}>
                          {entry.username}
                          {isCurrentUser && <span className="ml-1 text-[10px] text-emerald-500">(you)</span>}
                        </p>
                        {entry.country && (
                          <p className="text-xs text-zinc-600">{entry.country}</p>
                        )}
                      </div>
                    </div>

                    {/* Score */}
                    <p className="text-right font-mono text-sm text-emerald-400 font-semibold">
                      {(entry.score || entry.xp_points || 0).toLocaleString()}
                    </p>

                    {/* Change */}
                    <div className="text-right">
                      <RankChange change={entry.rank_change} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Current user pinned at bottom if not visible */}
          {currentUserEntry && !entries.slice(0, 20).find((e) => e.username === user?.username) && (
            <div className="p-3 rounded-xl bg-emerald-900/10 border border-emerald-700/30">
              <p className="text-xs text-zinc-500 mb-2">Your Ranking</p>
              <div className="flex items-center gap-3">
                <span className="text-sm font-bold text-zinc-400">#{currentUserEntry.rank}</span>
                <span className="text-sm text-emerald-300">{currentUserEntry.username}</span>
                <span className="ml-auto font-mono text-sm text-emerald-400">{(currentUserEntry.score || 0).toLocaleString()}</span>
              </div>
            </div>
          )}

          {entries.length === 0 && (
            <div className="text-center py-16 text-zinc-600">
              <p className="text-4xl mb-3">🏆</p>
              <p>No leaderboard data available yet.</p>
            </div>
          )}
        </>
      )}
    </div>
  );
}
