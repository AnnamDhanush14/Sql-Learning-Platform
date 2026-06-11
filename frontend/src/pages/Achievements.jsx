import React, { useState } from 'react';
import { useAchievements, useBadges } from '../hooks/achievements/useAchievements';
import { SectionLoader } from '../components/ui/PageLoader';
import Badge from '../components/ui/Badge';

const TIER_STYLES = {
  gold: 'from-amber-900/40 to-yellow-900/20 border-amber-500/40 shadow-amber-900/20',
  silver: 'from-zinc-700/40 to-zinc-800/20 border-zinc-500/40 shadow-zinc-900/20',
  bronze: 'from-orange-900/30 to-orange-900/10 border-orange-600/40 shadow-orange-900/10',
  default: 'from-zinc-900/40 to-zinc-800/20 border-zinc-700/40',
};

const TIER_BADGE = { gold: 'warning', silver: 'neutral', bronze: 'neutral' };

const CATEGORY_ICONS = {
  progress: '📈',
  streak: '🔥',
  sandbox: '⚗️',
  secret: '🔮',
  social: '👥',
  default: '🏅',
};

function AchievementCard({ achievement }) {
  const { name, description, icon, is_earned, is_secret, tier, reward_xp, reward_coins, earned_at, category } = achievement;
  const locked = !is_earned && is_secret;
  const tierStyle = TIER_STYLES[tier] || TIER_STYLES.default;
  const catIcon = CATEGORY_ICONS[category] || CATEGORY_ICONS.default;

  return (
    <div
      className={`
        relative p-5 rounded-2xl border bg-gradient-to-br shadow-lg transition-all duration-200
        ${is_earned ? `${tierStyle} hover:-translate-y-1` : 'from-zinc-900/40 to-zinc-900/20 border-zinc-800/40 opacity-70'}
      `}
    >
      {/* Earned glow */}
      {is_earned && tier === 'gold' && (
        <div className="absolute -inset-px rounded-2xl bg-gradient-to-br from-amber-500/20 to-transparent blur-md -z-10" />
      )}

      {/* Icon area */}
      <div className="flex items-start justify-between mb-3">
        <div className={`
          w-12 h-12 rounded-xl flex items-center justify-center text-2xl
          ${is_earned ? 'bg-zinc-800/60' : 'bg-zinc-900/60'}
          ${locked ? 'filter blur-sm' : ''}
        `}>
          {locked ? '🔒' : (icon || catIcon)}
        </div>
        {tier && is_earned && (
          <Badge variant={TIER_BADGE[tier] || 'neutral'}>
            {tier.toUpperCase()}
          </Badge>
        )}
        {!is_earned && !is_secret && (
          <Badge variant="neutral">Locked</Badge>
        )}
      </div>

      {/* Content */}
      <div className={locked ? 'filter blur-sm select-none' : ''}>
        <h3 className="font-display font-semibold text-sm text-zinc-100 mb-1">
          {locked ? '???' : name}
        </h3>
        <p className="text-xs text-zinc-500 leading-relaxed mb-3">
          {locked ? 'Keep playing to discover this secret achievement!' : description}
        </p>
      </div>

      {/* Rewards */}
      {(reward_xp || reward_coins) && (
        <div className="flex items-center gap-3 text-xs">
          {reward_xp && <span className="text-emerald-400">+{reward_xp} XP</span>}
          {reward_coins && <span className="text-amber-400">+{reward_coins} 💰</span>}
        </div>
      )}

      {/* Earned timestamp */}
      {is_earned && earned_at && (
        <p className="text-[10px] text-zinc-600 mt-2">
          Earned {new Date(earned_at).toLocaleDateString()}
        </p>
      )}

      {/* Sparkle animation for gold earned */}
      {is_earned && tier === 'gold' && (
        <div className="absolute top-2 right-2">
          <span className="text-xs animate-bounce">✨</span>
        </div>
      )}
    </div>
  );
}

const CATEGORIES = ['all', 'progress', 'streak', 'sandbox', 'social', 'secret'];
const FILTER_LABELS = { all: 'All', progress: '📈 Progress', streak: '🔥 Streak', sandbox: '⚗️ Sandbox', social: '👥 Social', secret: '🔮 Secret' };

export default function Achievements() {
  const { data: achievements, isLoading } = useAchievements();
  const [filter, setFilter] = useState('all');
  const [showEarned, setShowEarned] = useState('all'); // 'all' | 'earned' | 'locked'

  const achievementArr = Array.isArray(achievements) ? achievements : achievements?.results || [];

  const filtered = achievementArr.filter((a) => {
    const categoryMatch = filter === 'all' || a.category === filter;
    const earnedMatch = showEarned === 'all' || (showEarned === 'earned' ? a.is_earned : !a.is_earned);
    return categoryMatch && earnedMatch;
  });

  const earnedCount = achievementArr.filter((a) => a.is_earned).length;

  if (isLoading) return <SectionLoader />;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-zinc-100">Achievements</h1>
          <p className="text-sm text-zinc-500 mt-1">
            {earnedCount} of {achievementArr.length} unlocked
          </p>
        </div>
        
        {/* Earned/Locked toggle */}
        <div className="flex items-center gap-2">
          {['all', 'earned', 'locked'].map((v) => (
            <button
              key={v}
              onClick={() => setShowEarned(v)}
              className={`
                px-3 py-1.5 rounded-lg text-xs font-medium capitalize transition-colors
                ${showEarned === v ? 'bg-brand-emerald text-white' : 'bg-zinc-800 text-zinc-400 hover:bg-zinc-700'}
              `}
            >
              {v}
            </button>
          ))}
        </div>
      </div>

      {/* Progress bar */}
      <div className="p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-zinc-400">Collection Progress</span>
          <span className="text-xs text-zinc-500">{achievementArr.length > 0 ? ((earnedCount / achievementArr.length) * 100).toFixed(0) : 0}%</span>
        </div>
        <div className="h-2 bg-zinc-800 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-amber-500 to-yellow-500 rounded-full transition-all"
            style={{ width: `${achievementArr.length > 0 ? (earnedCount / achievementArr.length) * 100 : 0}%` }}
          />
        </div>
      </div>

      {/* Category filter */}
      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            onClick={() => setFilter(cat)}
            className={`
              px-3 py-1.5 rounded-lg text-xs font-medium transition-colors
              ${filter === cat ? 'bg-brand-emerald text-white' : 'bg-zinc-800/60 border border-zinc-700/60 text-zinc-400 hover:text-zinc-200'}
            `}
          >
            {FILTER_LABELS[cat]}
          </button>
        ))}
      </div>

      {/* Achievement grid */}
      {filtered.length > 0 ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filtered.map((a, i) => <AchievementCard key={a.id || i} achievement={a} />)}
        </div>
      ) : (
        <div className="text-center py-20 text-zinc-600">
          <p className="text-4xl mb-3">🏅</p>
          <p>No achievements match your filters.</p>
        </div>
      )}
    </div>
  );
}
