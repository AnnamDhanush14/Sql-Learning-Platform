/**
 * useQuery and useMutation hooks — React Query integration layer.
 * All hooks map to the API modules and cache keys defined in frontend_architecture.md.
 */

// ─── Levels ──────────────────────────────────────────────────────────────────
export { useLevels, useArcs, useLevelDetail } from './levels/useLevels';

// ─── Progress ─────────────────────────────────────────────────────────────────
export { useProgress } from './progress/useProgress';

// ─── Gamification ─────────────────────────────────────────────────────────────
export { useWallet, useXPHistory } from './gamification/useWallet';

// ─── Achievements ─────────────────────────────────────────────────────────────
export { useAchievements, useBadges } from './achievements/useAchievements';

// ─── Challenges ───────────────────────────────────────────────────────────────
export { useTodayChallenge } from './challenges/useChallenges';

// ─── Leaderboards ─────────────────────────────────────────────────────────────
export { useLeaderboard } from './leaderboards/useLeaderboard';

// ─── Notifications ────────────────────────────────────────────────────────────
export { useNotifications, useMarkRead, useMarkAllRead } from './notifications/useNotifications';

// ─── Analytics ────────────────────────────────────────────────────────────────
export { useAnalyticsDashboard } from './analytics/useAnalytics';

// ─── Sandbox ──────────────────────────────────────────────────────────────────
export { useExecuteQuery, useSubmitSolution } from './sandbox/useSandbox';

// ─── AI Tutor ─────────────────────────────────────────────────────────────────
export { useTutorSession, usePostMessage, useTriggerAnalysis } from './tutor/useTutor';

// ─── Profile ──────────────────────────────────────────────────────────────────
export { useProfile, useUpdateProfile } from './profile/useProfile';
