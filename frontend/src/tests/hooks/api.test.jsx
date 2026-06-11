/**
 * Integration tests for React Query API hooks.
 * Tests use MSW to intercept HTTP requests and validate hook behaviour.
 */
import { describe, it, expect, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import React from 'react';

// ── Test Wrapper ─────────────────────────────────────────────────
function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });
  return ({ children }) => (
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>{children}</MemoryRouter>
    </QueryClientProvider>
  );
}

// ── Levels hooks ─────────────────────────────────────────────────
describe('useLevels', () => {
  it('fetches and returns level list', async () => {
    const { useLevels } = await import('../../hooks/levels/useLevels');
    const { result } = renderHook(() => useLevels(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const data = result.current.data;
    const levels = Array.isArray(data) ? data : data?.results || [];
    expect(levels.length).toBeGreaterThan(0);
    expect(levels[0]).toHaveProperty('title');
  });

  it('fetches arcs', async () => {
    const { useArcs } = await import('../../hooks/levels/useLevels');
    const { result } = renderHook(() => useArcs(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const arcs = Array.isArray(result.current.data) ? result.current.data : result.current.data?.results || [];
    expect(arcs[0]).toHaveProperty('name');
  });

  it('fetches level detail by id', async () => {
    const { useLevelDetail } = await import('../../hooks/levels/useLevels');
    const { result } = renderHook(() => useLevelDetail('1'), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toHaveProperty('title');
    expect(result.current.data).toHaveProperty('instructions');
  });
});

// ── Progress hook ─────────────────────────────────────────────────
describe('useProgress', () => {
  it('returns progress summary data', async () => {
    const { useProgress } = await import('../../hooks/progress/useProgress');
    const { result } = renderHook(() => useProgress(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toHaveProperty('levels_completed');
    expect(result.current.data).toHaveProperty('completion_percentage');
  });
});

// ── Achievements hook ─────────────────────────────────────────────
describe('useAchievements', () => {
  it('returns achievement list', async () => {
    const { useAchievements } = await import('../../hooks/achievements/useAchievements');
    const { result } = renderHook(() => useAchievements(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const achievements = Array.isArray(result.current.data) ? result.current.data : result.current.data?.results || [];
    expect(achievements.length).toBeGreaterThan(0);
    expect(achievements[0]).toHaveProperty('name');
    expect(achievements[0]).toHaveProperty('is_earned');
  });

  it('filters earned achievements client-side', async () => {
    const { useAchievements } = await import('../../hooks/achievements/useAchievements');
    const { result } = renderHook(() => useAchievements(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const achievements = Array.isArray(result.current.data) ? result.current.data : result.current.data?.results || [];
    const earned = achievements.filter((a) => a.is_earned);
    expect(earned.length).toBeGreaterThan(0);
  });
});

// ── Daily Challenge hook ──────────────────────────────────────────
describe('useTodayChallenge', () => {
  it('returns today\'s challenge', async () => {
    const { useTodayChallenge } = await import('../../hooks/challenges/useChallenges');
    const { result } = renderHook(() => useTodayChallenge(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toHaveProperty('title');
    expect(result.current.data).toHaveProperty('current_count');
    expect(result.current.data).toHaveProperty('target_count');
  });
});

// ── Leaderboard hook ──────────────────────────────────────────────
describe('useLeaderboard', () => {
  it('returns leaderboard entries for global scope', async () => {
    const { useLeaderboard } = await import('../../hooks/leaderboards/useLeaderboard');
    const { result } = renderHook(() => useLeaderboard('global'), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const entries = Array.isArray(result.current.data) ? result.current.data : result.current.data?.results || [];
    expect(entries.length).toBeGreaterThan(0);
    expect(entries[0]).toHaveProperty('username');
    expect(entries[0]).toHaveProperty('score');
  });
});

// ── Analytics hook ────────────────────────────────────────────────
describe('useAnalyticsDashboard', () => {
  it('returns dashboard analytics', async () => {
    const { useAnalyticsDashboard } = await import('../../hooks/analytics/useAnalytics');
    const { result } = renderHook(() => useAnalyticsDashboard(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data).toHaveProperty('total_xp');
    expect(result.current.data).toHaveProperty('levels_completed');
  });
});

// ── Notifications hook ────────────────────────────────────────────
describe('useNotifications', () => {
  it('returns notification list with unread count', async () => {
    const { useNotifications } = await import('../../hooks/notifications/useNotifications');
    const { result } = renderHook(() => useNotifications(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    const data = result.current.data;
    const notifications = Array.isArray(data) ? data : data?.results || [];
    expect(notifications.length).toBeGreaterThan(0);
    expect(notifications[0]).toHaveProperty('title');
    expect(notifications[0]).toHaveProperty('is_read');
  });
});

// ── Sandbox mutations ─────────────────────────────────────────────
describe('useExecuteQuery', () => {
  it('executes a SQL query and returns rows', async () => {
    const { useExecuteQuery } = await import('../../hooks/sandbox/useSandbox');
    const { result } = renderHook(() => useExecuteQuery(), { wrapper: createWrapper() });

    await result.current.mutateAsync({ sql: 'SELECT * FROM employees' });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data).toHaveProperty('rows');
    expect(result.current.data).toHaveProperty('columns');
    expect(result.current.data.rows.length).toBe(2);
  });
});

describe('useSubmitSolution', () => {
  it('returns is_correct true for valid SQL', async () => {
    const { useSubmitSolution } = await import('../../hooks/sandbox/useSandbox');
    const { result } = renderHook(() => useSubmitSolution(), { wrapper: createWrapper() });

    await result.current.mutateAsync({ sql: 'SELECT id FROM employees', level_id: '1' });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data.is_correct).toBe(true);
    expect(result.current.data.reward).toHaveProperty('xp_earned');
  });

  it('returns is_correct false for invalid SQL', async () => {
    const { useSubmitSolution } = await import('../../hooks/sandbox/useSandbox');
    const { result } = renderHook(() => useSubmitSolution(), { wrapper: createWrapper() });

    await result.current.mutateAsync({ sql: 'DROP TABLE employees', level_id: '1' });
    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data.is_correct).toBe(false);
    expect(result.current.data.feedback).toBeTruthy();
  });
});
