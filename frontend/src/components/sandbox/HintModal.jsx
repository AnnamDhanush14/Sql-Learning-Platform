import React from 'react';
import Modal from '../ui/Modal';
import Button from '../ui/Button';

/**
 * HintModal component wrapping our UI Modal element.
 * Manages progressive hints confirmation options:
 * - Shows cost/penalty breakdowns if locked, prompting confirmation.
 * - Displays revealed clue text description details if unlocked.
 */
export default function HintModal({
  isOpen,
  onClose,
  onReveal,
  hint,
  isLoading = false,
}) {
  if (!hint) return null;

  const isUnlocked = hint.is_unlocked;

  return (
    <Modal
      open={isOpen}
      onClose={onClose}
      title={isUnlocked ? `Progressive Hint — Tier ${hint.tier}` : `Unlock Hint — Tier ${hint.tier}`}
    >
      <div className="flex flex-col gap-4 text-sm text-zinc-300 select-none">
        {isUnlocked ? (
          /* Unlocked Clue Display */
          <div className="space-y-3">
            <p className="text-zinc-200 bg-zinc-950 p-4 border border-zinc-800 rounded-lg font-medium">
              {hint.content}
            </p>
            <p className="text-xs text-zinc-500 font-sans">
              This hint has been unlocked. You can review it anytime without additional penalties or coin costs.
            </p>
          </div>
        ) : (
          /* Locked Clue Confirmation Workflow */
          <div className="space-y-4">
            <p className="text-zinc-400">
              Unlocking this hint will reveal progressive clues. Please choose one of the following options:
            </p>
            
            {/* Costs Panels */}
            <div className="grid grid-cols-2 gap-3">
              {/* Option A: XP Penalty */}
              <div className="p-3 bg-zinc-950 border border-zinc-800 rounded-lg flex flex-col items-center justify-center text-center gap-1">
                <span className="text-[10px] text-zinc-500 font-bold uppercase">OPTION A</span>
                <span className="text-red-400 font-bold flex items-center gap-0.5">
                  -{hint.xp_penalty || 20} XP
                </span>
                <span className="text-[9px] text-zinc-600 font-semibold uppercase">XP Deduction</span>
              </div>

              {/* Option B: Coins Purchase */}
              <div className="p-3 bg-zinc-950 border border-zinc-800 rounded-lg flex flex-col items-center justify-center text-center gap-1">
                <span className="text-[10px] text-zinc-500 font-bold uppercase">OPTION B</span>
                <span className="text-brand-gold font-bold flex items-center gap-0.5">
                  {hint.cost_coins || 15} Coins
                </span>
                <span className="text-[9px] text-zinc-600 font-semibold uppercase">Coin Purchase</span>
              </div>
            </div>

            {/* Actions Toolbar */}
            <div className="border-t border-zinc-800/50 pt-4 flex gap-3 justify-end">
              <Button variant="ghost" onClick={onClose} disabled={isLoading}>
                Cancel
              </Button>
              
              <Button
                variant="outline"
                size="sm"
                onClick={() => onReveal(hint.tier, false)}
                isLoading={isLoading}
              >
                Unlock with XP
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={() => onReveal(hint.tier, true)}
                isLoading={isLoading}
              >
                Buy with Coins
              </Button>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
}
