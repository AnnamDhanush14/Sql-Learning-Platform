import React from 'react';
import { useGamificationStore } from '../../store/gamificationStore';

/**
 * Gold coin balance display widget.
 * Supports compact/standard formats and optional animated transaction delta indicators.
 */
export default function CoinDisplay({
  coins: propCoins,
  variant = 'standard',
  delta,
  className = '',
}) {
  const storeCoins = useGamificationStore((state) => state.coins);
  const coins = propCoins !== undefined ? propCoins : storeCoins;

  // Format coin balance
  const formattedCoins = new Intl.NumberFormat().format(coins);

  return (
    <div 
      className={`inline-flex items-center gap-2 select-none font-semibold ${className}`}
      aria-label={`${coins} gold coins`}
    >
      {/* Coin Icon svg */}
      <svg 
        className={`text-brand-gold animate-pulse shrink-0 ${variant === 'compact' ? 'w-4 h-4' : 'w-6 h-6'}`}
        fill="currentColor" 
        viewBox="0 0 24 24"
      >
        <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth={2} fill="rgba(245, 158, 11, 0.2)" />
        <circle cx="12" cy="12" r="6" stroke="currentColor" strokeWidth={1.5} />
      </svg>
      
      {/* Coin Value Text */}
      <span className={`text-zinc-100 ${variant === 'compact' ? 'text-xs' : 'text-base font-bold'}`}>
        {formattedCoins}
      </span>

      {/* Transaction Delta Overlay */}
      {delta !== undefined && delta !== 0 && (
        <span 
          className={`text-xs font-bold transition-all duration-300 ml-1 animate-bounce
            ${delta > 0 ? 'text-emerald-400' : 'text-red-400'}
          `}
          role="status"
          aria-live="polite"
        >
          {delta > 0 ? `+${delta}` : delta}
        </span>
      )}
    </div>
  );
}
