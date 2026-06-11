/**
 * Unit tests for useAuthStore
 * Validates state transitions for login, logout, initializeAuth, clearAuth.
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import { useAuthStore } from '../../store/authStore';

// Reset the store state before each test
beforeEach(() => {
  useAuthStore.getState().clearAuth();
});

describe('useAuthStore', () => {
  describe('initial state', () => {
    it('starts unauthenticated with no user or token', () => {
      const { user, accessToken, isAuthenticated, isLoading, error } = useAuthStore.getState();
      expect(user).toBeNull();
      expect(accessToken).toBeNull();
      expect(isAuthenticated).toBe(false);
      expect(isLoading).toBe(false);
      expect(error).toBeNull();
    });
  });

  describe('setAccessToken', () => {
    it('sets the access token and marks authenticated', () => {
      act(() => useAuthStore.getState().setAccessToken('tok-123'));
      const { accessToken, isAuthenticated } = useAuthStore.getState();
      expect(accessToken).toBe('tok-123');
      expect(isAuthenticated).toBe(true);
    });

    it('clears authentication when given null', () => {
      act(() => useAuthStore.getState().setAccessToken(null));
      expect(useAuthStore.getState().isAuthenticated).toBe(false);
    });
  });

  describe('setUser', () => {
    it('stores user object in state', () => {
      const user = { id: 1, username: 'alice' };
      act(() => useAuthStore.getState().setUser(user));
      expect(useAuthStore.getState().user).toEqual(user);
    });
  });

  describe('login', () => {
    it('sets user, accessToken, and isAuthenticated on success', async () => {
      await act(async () => {
        await useAuthStore.getState().login({ username: 'testuser', password: 'pass123' });
      });

      const { user, accessToken, isAuthenticated, isLoading, error } = useAuthStore.getState();
      expect(isAuthenticated).toBe(true);
      expect(accessToken).toBe('mock-access-token-abc123');
      expect(user).toMatchObject({ username: 'testuser' });
      expect(isLoading).toBe(false);
      expect(error).toBeNull();
    });

    it('sets error state on failed login', async () => {
      // Override handler to return 401
      const { server } = await import('../mocks/server');
      const { http, HttpResponse } = await import('msw');
      server.use(
        http.post('/api/v1/auth/login/', () =>
          HttpResponse.json(
            { status: 'error', error: { message: 'Invalid credentials' } },
            { status: 401 }
          )
        )
      );

      await act(async () => {
        try {
          await useAuthStore.getState().login({ username: 'bad', password: 'bad' });
        } catch (_) {}
      });

      const { isAuthenticated, error, isLoading } = useAuthStore.getState();
      expect(isAuthenticated).toBe(false);
      expect(error).toBeTruthy();
      expect(isLoading).toBe(false);
    });
  });

  describe('clearAuth', () => {
    it('resets all state to initial values', () => {
      // Set some state first
      act(() => {
        useAuthStore.getState().setAccessToken('tok-abc');
        useAuthStore.getState().setUser({ id: 1, username: 'alice' });
      });

      act(() => useAuthStore.getState().clearAuth());

      const { user, accessToken, isAuthenticated } = useAuthStore.getState();
      expect(user).toBeNull();
      expect(accessToken).toBeNull();
      expect(isAuthenticated).toBe(false);
    });
  });

  describe('initializeAuth', () => {
    it('restores authentication via silent refresh', async () => {
      await act(async () => {
        await useAuthStore.getState().initializeAuth();
      });

      const { accessToken, isAuthenticated } = useAuthStore.getState();
      expect(isAuthenticated).toBe(true);
      expect(accessToken).toBe('mock-refreshed-token-xyz789');
    });

    it('clears auth when refresh fails', async () => {
      const { server } = await import('../mocks/server');
      const { http, HttpResponse } = await import('msw');
      server.use(
        http.post('/api/v1/auth/token/refresh/', () =>
          HttpResponse.json({ status: 'error' }, { status: 401 })
        )
      );

      await act(async () => {
        await useAuthStore.getState().initializeAuth();
      });

      expect(useAuthStore.getState().isAuthenticated).toBe(false);
    });
  });
});
