import { create } from 'zustand';
import { configureStore } from './middleware';
import client from '../api/client';

const initialGamificationState = {
  xp: 0,
  coins: 0,
  streak: { current_streak: 0, longest_streak: 0 },
  wallet: null,
  transactions: [],
  isLoading: false,
  error: null,
};

export const useGamificationStore = create(
  configureStore(
    (set) => ({
      // State
      ...initialGamificationState,

      // Actions
      setWallet: (wallet) => 
        set({ wallet, coins: wallet?.balance || 0 }, false, 'gamification/setWallet'),

      updateXP: (amount) => 
        set((state) => ({ xp: state.xp + amount }), false, 'gamification/updateXP'),

      updateCoins: (amount) => 
        set((state) => ({ coins: state.coins + amount }), false, 'gamification/updateCoins'),

      updateStreak: (current, longest) => 
        set({ streak: { current_streak: current, longest_streak: longest } }, false, 'gamification/updateStreak'),

      fetchBalances: async () => {
        set({ isLoading: true, error: null }, false, 'gamification/fetchBalancesRequest');
        try {
          // Fetch coin balance
          const coinResponse = await client.get('/gamification/coins/history/');
          const coinsData = coinResponse.data.data;
          
          // Fetch XP balance (Assume dashboard payload has streak/XP, or fallback to ledger)
          const xpResponse = await client.get('/gamification/xp/history/');
          const xpData = xpResponse.data.data;
          
          const latestXPTransaction = xpData.results?.[0];
          const latestXP = latestXPTransaction ? latestXPTransaction.balance_after : 0;
          
          set({
            coins: coinsData.balance || 0,
            xp: latestXP,
            wallet: { balance: coinsData.balance || 0 },
            isLoading: false,
          }, false, 'gamification/fetchBalancesSuccess');
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to load balances';
          set({ error: errMsg, isLoading: false }, false, 'gamification/fetchBalancesFailure');
          throw error;
        }
      },

      fetchTransactions: async (type = 'all') => {
        set({ isLoading: true, error: null }, false, 'gamification/fetchTransactionsRequest');
        try {
          let results = [];
          if (type === 'coins' || type === 'all') {
            const coinResponse = await client.get('/gamification/coins/history/');
            results = [...results, ...coinResponse.data.data.results];
          }
          if (type === 'xp' || type === 'all') {
            const xpResponse = await client.get('/gamification/xp/history/');
            results = [...results, ...xpResponse.data.data.results];
          }
          
          // Sort transactions by date descending
          results.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
          
          set({ transactions: results, isLoading: false }, false, 'gamification/fetchTransactionsSuccess');
          return results;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to load transactions';
          set({ error: errMsg, isLoading: false }, false, 'gamification/fetchTransactionsFailure');
          throw error;
        }
      },

      resetGamification: () => {
        set({ ...initialGamificationState }, false, 'gamification/resetGamification');
      },
    }),
    'gamification'
  )
);
