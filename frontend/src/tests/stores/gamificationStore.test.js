/**
 * Unit tests for useGamificationStore
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { act } from '@testing-library/react';
import { useGamificationStore } from '../../store/gamificationStore';

beforeEach(() => {
  useGamificationStore.getState().resetStore();
});

describe('useGamificationStore', () => {
  describe('initial state', () => {
    it('starts with zero xp and coins', () => {
      const { xp, coins, streak } = useGamificationStore.getState();
      expect(xp).toBe(0);
      expect(coins).toBe(0);
      expect(streak).toBeNull();
    });
  });

  describe('setWallet', () => {
    it('updates xp and coins from wallet payload', () => {
      act(() => {
        useGamificationStore.getState().setWallet({ xp_balance: 1500, coin_balance: 250 });
      });
      const { xp, coins } = useGamificationStore.getState();
      expect(xp).toBe(1500);
      expect(coins).toBe(250);
    });
  });

  describe('updateXP', () => {
    it('increments xp by the given delta', () => {
      act(() => {
        useGamificationStore.getState().setWallet({ xp_balance: 500, coin_balance: 0 });
        useGamificationStore.getState().updateXP(100);
      });
      expect(useGamificationStore.getState().xp).toBe(600);
    });
  });

  describe('updateCoins', () => {
    it('increments coins by the given delta', () => {
      act(() => {
        useGamificationStore.getState().setWallet({ xp_balance: 0, coin_balance: 100 });
        useGamificationStore.getState().updateCoins(50);
      });
      expect(useGamificationStore.getState().coins).toBe(150);
    });

    it('supports negative delta for coin spend', () => {
      act(() => {
        useGamificationStore.getState().setWallet({ xp_balance: 0, coin_balance: 100 });
        useGamificationStore.getState().updateCoins(-30);
      });
      expect(useGamificationStore.getState().coins).toBe(70);
    });
  });

  describe('updateStreak', () => {
    it('stores streak data', () => {
      const streakData = { current_streak: 7, longest_streak: 14 };
      act(() => {
        useGamificationStore.getState().updateStreak(streakData);
      });
      expect(useGamificationStore.getState().streak).toEqual(streakData);
    });
  });

  describe('resetStore', () => {
    it('clears all gamification state', () => {
      act(() => {
        useGamificationStore.getState().setWallet({ xp_balance: 5000, coin_balance: 999 });
        useGamificationStore.getState().resetStore();
      });
      const { xp, coins, streak } = useGamificationStore.getState();
      expect(xp).toBe(0);
      expect(coins).toBe(0);
      expect(streak).toBeNull();
    });
  });
});
