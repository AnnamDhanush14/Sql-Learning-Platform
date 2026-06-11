import { create } from 'zustand';
import { configureStore } from './middleware';
import * as authAPI from '../api/auth';

export const useAuthStore = create(
  configureStore(
    (set, get) => ({
      // State
      user: null,
      accessToken: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      // Actions
      setAccessToken: (token) => 
        set({ accessToken: token, isAuthenticated: !!token }, false, 'auth/setAccessToken'),
        
      setUser: (user) => 
        set({ user }, false, 'auth/setUser'),
        
      login: async (credentials) => {
        set({ isLoading: true, error: null }, false, 'auth/loginRequest');
        try {
          const response = await authAPI.login(credentials);
          const { access_token, user } = response.data.data;
          
          set({
            user,
            accessToken: access_token,
            isAuthenticated: true,
            isLoading: false,
          }, false, 'auth/loginSuccess');
          
          return response.data;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Login failed';
          set({ error: errMsg, isLoading: false }, false, 'auth/loginFailure');
          throw error;
        }
      },

      logout: async () => {
        set({ isLoading: true }, false, 'auth/logoutRequest');
        try {
          await authAPI.logout();
        } catch (error) {
          console.error('Logout API failed:', error);
        } finally {
          get().clearAuth();
        }
      },

      initializeAuth: async () => {
        set({ isLoading: true, error: null }, false, 'auth/initializeAuthRequest');
        try {
          // Attempt silent token refresh via HttpOnly cookie
          const response = await authAPI.refreshToken();
          const { access_token } = response.data.data;
          
          set({
            accessToken: access_token,
            isAuthenticated: true,
            isLoading: false,
          }, false, 'auth/initializeAuthSuccess');
          
          return access_token;
        } catch (error) {
          set({ isLoading: false }, false, 'auth/initializeAuthFailure');
          get().clearAuth();
          return null;
        }
      },

      clearAuth: () => {
        set({
          user: null,
          accessToken: null,
          isAuthenticated: false,
          isLoading: false,
          error: null,
        }, false, 'auth/clearAuth');
      },
    }),
    'auth'
  )
);
