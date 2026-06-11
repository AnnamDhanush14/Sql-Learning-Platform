import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useGamificationStore } from '../store/gamificationStore';
import { useProgress } from '../hooks/progress/useProgress';
import { useAnalyticsDashboard } from '../hooks/analytics/useAnalytics';
import { useTodayChallenge } from '../hooks/challenges/useChallenges';
import { useLeaderboard } from '../hooks/leaderboards/useLeaderboard';
import { PATHS } from '../routes/paths';
import XPProgressBar from '../components/gamification/XPProgressBar';
import CoinDisplay from '../components/gamification/CoinDisplay';
import StreakIndicator from '../components/gamification/StreakIndicator';
import { Card, CardBody, CardHeader } from '../components/ui/Card';
import { SectionLoader } from '../components/ui/PageLoader';

function StatCard({ label, value, sub, color = 'text-emerald-400', icon }) {
  return (
    <div className="p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60 hover:border-zinc-700/60 transition-colors">
      <div className="flex items-center gap-2 mb-2">
        <span className="text-lg">{icon}</span>
        <span className="text-xs text-zinc-500 font-medium">{label}</span>
      </div>
      <p className={`text-2xl font-bold font-display ${color}`}>{value}</p>
      {sub && <p className="text-xs text-zinc-600 mt-1">{sub}</p>}
    </div>
  );
}

function QuickAction({ icon, title, desc, onClick, color }) {
  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-3 p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60 hover:border-zinc-600/60 hover:bg-zinc-800/40 transition-all text-left group"
    >
      <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-xl ${color} group-hover:-translate-y-0.5 transition-transform`}>
        {icon}
      </div>
      <div>
        <p className="text-sm font-semibold text-zinc-200">{title}</p>
        <p className="text-xs text-zinc-500">{desc}</p>
      </div>
      <svg className="ml-auto w-4 h-4 text-zinc-600 group-hover:text-zinc-400 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
      </svg>
    </button>
  );
}

export default function Dashboard() {
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const { xp, coins, streak } = useGamificationStore();

  const { data: progress, isLoading: progressLoading } = useProgress();
  const { data: analytics } = useAnalyticsDashboard();
  const { data: challenge } = useTodayChallenge();
  const { data: leaderboard } = useLeaderboard('global');

  const greeting = () => {
    const h = new Date().getHours();
    if (h < 12) return 'Good morning';
    if (h < 17) return 'Good afternoon';
    return 'Good evening';
  };

  const displayName = user?.display_name || user?.username || 'Learner';

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-zinc-100">
            {greeting()}, {displayName} 👋
          </h1>
          <p className="text-sm text-zinc-500 mt-1">Here's your progress overview</p>
        </div>
        <div className="flex items-center gap-3">
          <CoinDisplay coins={coins} variant="compact" />
          <StreakIndicator streak={streak?.current_streak || 0} isActive />
        </div>
      </div>

      {/* XP Bar */}
      <div className="p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
        <div className="flex items-center justify-between mb-3">
          <p className="text-sm font-semibold text-zinc-300">Experience Points</p>
          <span className="text-xs text-zinc-500">Level {analytics?.platform_level || 1}</span>
        </div>
        <XPProgressBar currentXP={xp} requiredXP={analytics?.next_level_xp || 1000} showValues />
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon="🎯"
          label="Levels Completed"
          value={progress?.levels_completed || 0}
          sub={`of ${progress?.total_levels || 100} total`}
          color="text-emerald-400"
        />
        <StatCard
          icon="⚡"
          label="Total XP Earned"
          value={xp.toLocaleString()}
          sub="experience points"
          color="text-amber-400"
        />
        <StatCard
          icon="🔥"
          label="Current Streak"
          value={`${streak?.current_streak || 0}d`}
          sub={`Best: ${streak?.longest_streak || 0} days`}
          color="text-orange-400"
        />
        <StatCard
          icon="💰"
          label="Coins Balance"
          value={coins.toLocaleString()}
          sub="SQL coins"
          color="text-yellow-400"
        />
      </div>

      {/* Main content grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Left: Quick Actions */}
        <div className="lg:col-span-1 space-y-4">
          <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Quick Start</h2>
          <div className="space-y-2">
            <QuickAction
              icon="📚"
              title="Continue Learning"
              desc={`Level ${(progress?.current_level_id || 1)}`}
              onClick={() => navigate(PATHS.levels)}
              color="bg-emerald-500/15"
            />
            <QuickAction
              icon="🧠"
              title="AI Tutor Chat"
              desc="Get Socratic guidance"
              onClick={() => navigate(PATHS.tutor)}
              color="bg-violet-500/15"
            />
            <QuickAction
              icon="⚗️"
              title="SQL Sandbox"
              desc="Practice freely"
              onClick={() => navigate(PATHS.sandbox)}
              color="bg-amber-500/15"
            />
            <QuickAction
              icon="🏆"
              title="Leaderboards"
              desc="See your ranking"
              onClick={() => navigate(PATHS.leaderboards)}
              color="bg-blue-500/15"
            />
          </div>
        </div>

        {/* Center: Today's Challenge */}
        <div className="lg:col-span-1">
          <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider mb-4">Today's Challenge</h2>
          {challenge ? (
            <div className="p-5 rounded-xl bg-gradient-to-br from-amber-900/20 to-orange-900/10 border border-amber-700/30">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-2xl">🔥</span>
                <span className="text-xs font-medium text-amber-400 uppercase tracking-wider">Daily Challenge</span>
              </div>
              <h3 className="font-display font-semibold text-zinc-100 mb-2">{challenge.title || 'Daily SQL Challenge'}</h3>
              <p className="text-sm text-zinc-400 mb-4 leading-relaxed">{challenge.description || 'Complete today\'s challenge to maintain your streak!'}</p>
              
              {/* Progress bar */}
              <div className="mb-3">
                <div className="flex justify-between text-xs text-zinc-500 mb-1">
                  <span>Progress</span>
                  <span>{challenge.current_count || 0}/{challenge.target_count || 1}</span>
                </div>
                <div className="h-2 bg-zinc-800 rounded-full">
                  <div
                    className="h-full bg-amber-500 rounded-full transition-all"
                    style={{ width: `${Math.min(100, ((challenge.current_count || 0) / (challenge.target_count || 1)) * 100)}%` }}
                  />
                </div>
              </div>

              <div className="flex items-center gap-4 text-xs text-zinc-500">
                <span>🌟 {challenge.xp_multiplier || 1}x XP</span>
                <span>💰 {challenge.coin_multiplier || 1}x Coins</span>
              </div>
            </div>
          ) : (
            <div className="p-5 rounded-xl bg-zinc-900/60 border border-zinc-800/60 flex items-center justify-center h-48">
              <p className="text-sm text-zinc-600">No active challenge today</p>
            </div>
          )}
        </div>

        {/* Right: Leaderboard preview */}
        <div className="lg:col-span-1">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Top Players</h2>
            <button
              onClick={() => navigate(PATHS.leaderboards)}
              className="text-xs text-emerald-400 hover:text-emerald-300 transition-colors"
            >
              View all →
            </button>
          </div>
          <div className="space-y-2">
            {(leaderboard?.results || leaderboard || []).slice(0, 5).map((entry, i) => (
              <div key={entry.user_id || i} className="flex items-center gap-3 p-3 rounded-lg bg-zinc-900/60 border border-zinc-800/60">
                <span className={`
                  w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold
                  ${i === 0 ? 'bg-amber-500/20 text-amber-400' : i === 1 ? 'bg-zinc-500/20 text-zinc-400' : i === 2 ? 'bg-orange-500/20 text-orange-400' : 'bg-zinc-800 text-zinc-500'}
                `}>
                  {i + 1}
                </span>
                <span className="flex-1 text-sm text-zinc-300 truncate">{entry.username || entry.user?.username}</span>
                <span className="text-xs text-emerald-400 font-mono">{(entry.score || entry.xp_points || 0).toLocaleString()} XP</span>
              </div>
            ))}
            {(!leaderboard || (Array.isArray(leaderboard) ? leaderboard : leaderboard?.results || []).length === 0) && (
              <p className="text-sm text-zinc-600 text-center py-8">Leaderboard loading…</p>
            )}
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      {analytics?.recent_activity && analytics.recent_activity.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider mb-4">Recent Activity</h2>
          <div className="space-y-2">
            {analytics.recent_activity.slice(0, 5).map((act, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-lg bg-zinc-900/40 border border-zinc-800/40">
                <span className="text-lg">{act.icon || '📋'}</span>
                <div className="flex-1">
                  <p className="text-sm text-zinc-300">{act.description || act.action}</p>
                  <p className="text-xs text-zinc-600">{act.created_at ? new Date(act.created_at).toLocaleDateString() : ''}</p>
                </div>
                {act.xp_earned && (
                  <span className="text-xs text-emerald-400 font-mono">+{act.xp_earned} XP</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
