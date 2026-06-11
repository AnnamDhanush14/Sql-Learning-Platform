import React from 'react';
import Badge from '../ui/Badge';

/**
 * Level selection card showing status, difficulty, description objectives, and XP/coin awards.
 * Focus indicators, keyboard navigation, and ARIA configurations are fully supported.
 */
export default function LevelCard({
  level,
  status = 'locked',
  onClick,
  className = '',
}) {
  if (!level) return null;

  const isLocked = status === 'locked';
  const isCompleted = status === 'completed';

  const getBorderColor = () => {
    if (isCompleted) return 'border-emerald-500/30 hover:border-emerald-500 bg-zinc-900/60';
    if (isLocked) return 'border-zinc-800 opacity-60 pointer-events-none bg-zinc-900/20';
    return 'border-zinc-800 hover:border-brand-emerald bg-zinc-900';
  };

  const getDifficultyColor = (diff) => {
    const d = diff?.toLowerCase();
    if (d === 'beginner') return 'success';
    if (d === 'intermediate') return 'info';
    if (d === 'advanced') return 'warning';
    return 'danger';
  };

  return (
    <button
      type="button"
      onClick={isLocked ? undefined : onClick}
      disabled={isLocked}
      className={`w-full text-left p-5 rounded-xl border flex flex-col gap-3 transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-brand-emerald/50 group select-none ${getBorderColor()} ${className}`}
      aria-label={`Level ${level.id}: ${level.title}. Status: ${status}. Reward: ${level.xp_reward} XP, ${level.coin_reward} Coins.`}
    >
      <div className="flex items-center justify-between w-full">
        <div className="flex items-center gap-2.5">
          {/* Level Index Badge */}
          <span className={`w-7 h-7 rounded-lg text-xs font-bold flex items-center justify-center border
            ${isCompleted ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' : ''}
            ${isLocked ? 'bg-zinc-800/40 text-zinc-500 border-zinc-800' : ''}
            ${!isCompleted && !isLocked ? 'bg-zinc-800 text-zinc-300 border-zinc-700' : ''}
          `}>
            {level.id}
          </span>
          <h3 className={`text-base font-bold font-display group-hover:text-zinc-100 transition-colors
            ${isLocked ? 'text-zinc-500' : 'text-zinc-200'}
          `}>
            {level.title}
          </h3>
        </div>
        
        {/* Difficulty Badge */}
        <Badge variant={getDifficultyColor(level.difficulty)}>
          {level.difficulty}
        </Badge>
      </div>

      {/* Rewards details */}
      <div className="flex items-center gap-4 text-xs font-semibold text-zinc-500">
        <span className="flex items-center gap-1">
          <svg className="w-4 h-4 text-brand-emerald shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          {level.xp_reward} XP
        </span>
        <span className="flex items-center gap-1">
          <svg className="w-4 h-4 text-brand-gold shrink-0" fill="currentColor" viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth={2} fill="transparent" />
            <circle cx="12" cy="12" r="4" stroke="currentColor" strokeWidth={2} />
          </svg>
          {level.coin_reward} Coins
        </span>
      </div>

      {/* Status Indicators */}
      <div className="flex items-center justify-between w-full border-t border-zinc-800/50 pt-2.5 text-xs">
        <span className={`font-semibold
          ${isCompleted ? 'text-emerald-400' : ''}
          ${isLocked ? 'text-zinc-600' : ''}
          ${!isCompleted && !isLocked ? 'text-brand-emerald' : ''}
        `}>
          {isCompleted && 'Completed'}
          {isLocked && 'Locked'}
          {!isCompleted && !isLocked && 'Start Level'}
        </span>
        
        {!isLocked && (
          <svg className="w-4 h-4 text-zinc-500 group-hover:text-zinc-100 group-hover:translate-x-1 transition-all" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
          </svg>
        )}
      </div>
    </button>
  );
}
