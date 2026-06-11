import { devtools } from 'zustand/middleware';

/**
 * Reusable store creator that configures devtools and appends a generic state-reset action.
 * It automatically captures all initial state properties (non-functions) and generates
 * a `resetStore()` action to restore the store to its pristine state.
 * 
 * @param {Function} storeCreator Zustand store definition slice
 * @param {string} name Store name identifier for devtools tracking
 */
export const configureStore = (storeCreator, name) => {
  return devtools(
    (set, get, api) => {
      const store = storeCreator(set, get, api);
      
      // Capture initial state properties (exclude functions)
      const initialState = Object.fromEntries(
        Object.entries(store).filter(([_, value]) => typeof value !== 'function')
      );
      
      return {
        ...store,
        resetStore: () => set(initialState, false, `${name}/reset`),
      };
    },
    { name }
  );
};
