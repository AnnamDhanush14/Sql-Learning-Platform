import React from 'react';
import { useGamificationStore } from '../../store/gamificationStore';

/**
 * Streak milestone flame indicator component.
 * Features custom designs for weekly (7 days), monthly (30 days), and centennial (100 days) streaks.
 */
export default function StreakIndicator({
  streak: propStreak,
  isActive: propIsActive,
  className = '',
}) {
  const storeStreak = useGamificationStore((state) => state.streak);
  
  const streakCount = propStreak !== undefined ? propStreak : (storeStreak?.current_streak || 0);
  const active = propIsActive !== undefined ? propIsActive : streakCount > 0;

  // Milestone styling mapping
  const getMilestoneStyles = () => {
    if (!active) return 'text-zinc-500 bg-zinc-900 border-zinc-800 opacity-60';
    if (streakCount >= 100) return 'text-red-500 bg-red-500/10 border-red-500/30 animate-bounce';
    if (streakCount >= 30) return 'text-brand-purple bg-brand-purple/10 border-brand-purple/30 shadow-md';
    if (streakCount >= 7) return 'text-amber-500 bg-amber-500/10 border-amber-500/30';
    return 'text-zinc-300 bg-zinc-900 border-zinc-800';
  };

  const getFlameColor = () => {
    if (!active) return 'text-zinc-600';
    if (streakCount >= 100) return 'text-red-500 drop-shadow-[0_0_8px_rgba(239,68,68,0.5)]';
    if (streakCount >= 30) return 'text-brand-purple drop-shadow-[0_0_8px_rgba(139,92,246,0.5)]';
    return 'text-brand-gold drop-shadow-[0_0_6px_rgba(245,158,11,0.4)]';
  };

  return (
    <div 
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-xs font-bold select-none transition-all duration-300 ${getMilestoneStyles()} ${className}`}
      aria-label={`${streakCount} day streak, ${active ? 'active' : 'inactive'}`}
    >
      {/* Flame Icon svg */}
      <svg 
        className={`w-4 h-4 transition-transform group-hover:scale-110 shrink-0 ${getFlameColor()}`} 
        fill="currentColor" 
        viewBox="0 0 24 24"
      >
        <path d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
        <path d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
      
      <span>{streakCount} {streakCount === 1 ? 'Day' : 'Days'}</span>
    </div>
  );
}
