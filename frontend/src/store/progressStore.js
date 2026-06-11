import { create } from 'zustand';
import { configureStore } from './middleware';
import client from '../api/client';

const initialProgressState = {
  currentLevel: 1,
  completedLevels: [],
  progressStats: null,
  isLoading: false,
  error: null,
};

export const useProgressStore = create(
  configureStore(
    (set) => ({
      // State
      ...initialProgressState,

      // Actions
      fetchProgress: async () => {
        set({ isLoading: true, error: null }, false, 'progress/fetchRequest');
        try {
          const response = await client.get('/progress/summary/');
          const data = response.data.data;
          
          set({
            currentLevel: data.current_level_number,
            completedLevels: Array.from({ length: data.levels_completed }, (_, i) => i + 1),
            progressStats: data,
            isLoading: false,
          }, false, 'progress/fetchSuccess');
          
          return data;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to load progress';
          set({ error: errMsg, isLoading: false }, false, 'progress/fetchFailure');
          throw error;
        }
      },

      updateProgress: (levelId, completed, stats = null) => {
        set((state) => {
          const completedLevels = [...state.completedLevels];
          if (completed && !completedLevels.includes(levelId)) {
            completedLevels.push(levelId);
          }
          const nextLevel = Math.max(state.currentLevel, completed ? levelId + 1 : levelId);
          return {
            completedLevels,
            currentLevel: nextLevel,
            progressStats: stats ? { ...state.progressStats, ...stats } : state.progressStats,
          };
        }, false, 'progress/updateProgress');
      },

      resetProgress: () => {
        set({ ...initialProgressState }, false, 'progress/resetProgress');
      },
    }),
    'progress'
  )
);
