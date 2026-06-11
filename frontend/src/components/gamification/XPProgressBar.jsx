import React from 'react';
import { useGamificationStore } from '../../store/gamificationStore';

/**
 * XP Progress Bar component styled with Tailwind CSS.
 * Supports compact/full modes, sizes, and direct prop overrides for testing.
 */
export default function XPProgressBar({
  currentXP: propXP,
  requiredXP = 1000,
  showValues = true,
  size = 'md',
  className = '',
}) {
  const storeXP = useGamificationStore((state) => state.xp);
  
  // Support direct prop overrides, fallback to Zustand store values
  const xp = propXP !== undefined ? propXP : storeXP;
  const percentage = Math.min(100, Math.max(0, (xp / requiredXP) * 100));
  
  const sizes = {
    sm: 'h-2 text-xs',
    md: 'h-4 text-sm',
    lg: 'h-6 text-base',
  };

  return (
    <div className={`w-full flex flex-col gap-1.5 ${className}`}>
      {showValues && (
        <div className="flex justify-between items-center text-xs font-semibold text-zinc-400">
          <span>XP Progress</span>
          <span>{xp} / {requiredXP} XP ({percentage.toFixed(0)}%)</span>
        </div>
      )}
      
      <div 
        className={`w-full bg-zinc-800 rounded-full overflow-hidden border border-zinc-700/50 ${sizes[size]}`}
        role="progressbar"
        aria-valuenow={xp}
        aria-valuemin={0}
        aria-valuemax={requiredXP}
        aria-label="Experience Points Progress"
      >
        <div 
          className="h-full bg-brand-emerald rounded-full transition-all duration-500 ease-out"
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
}
