/**
 * MSW API Handlers — mock every backend endpoint used in tests.
 * All handlers follow the envelope: { status: 'success', data: {...} }
 */
import { http, HttpResponse } from 'msw';

const API = '/api/v1';

// ── Auth ───────────────────────────────────────────────────────
const authHandlers = [
  http.post(`${API}/auth/login/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        access_token: 'mock-access-token-abc123',
        user: { id: 1, username: 'testuser', email: 'test@example.com', display_name: 'Test User' },
      },
    })
  ),
  http.post(`${API}/auth/register/`, () =>
    HttpResponse.json(
      {
        status: 'success',
        data: { message: 'Account created successfully' },
      },
      { status: 201 }
    )
  ),
  http.post(`${API}/auth/logout/`, () =>
    HttpResponse.json({ status: 'success', data: {} })
  ),
  http.post(`${API}/auth/token/refresh/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { access_token: 'mock-refreshed-token-xyz789' },
    })
  ),
  http.get(`${API}/auth/me/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { id: 1, username: 'testuser', email: 'test@example.com' },
    })
  ),
];

// ── Profile ────────────────────────────────────────────────────
const profileHandlers = [
  http.get(`${API}/profile/me/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        id: 1,
        username: 'testuser',
        display_name: 'Test User',
        email: 'test@example.com',
        bio: 'SQL learner',
        country: 'US',
        preferences: {
          theme_preference: 'dark',
          email_notifications: true,
          show_on_leaderboard: true,
        },
      },
    })
  ),
  http.patch(`${API}/profile/me/`, async ({ request }) => {
    const body = await request.json();
    return HttpResponse.json({
      status: 'success',
      data: { ...body, id: 1, username: 'testuser' },
    });
  }),
];

// ── Gamification ───────────────────────────────────────────────
const gamificationHandlers = [
  http.get(`${API}/gamification/wallet/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { xp_balance: 1500, coin_balance: 250 },
    })
  ),
  http.get(`${API}/gamification/streak/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { current_streak: 7, longest_streak: 14, last_activity_date: '2025-06-10' },
    })
  ),
  http.get(`${API}/gamification/xp/history/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { results: [{ amount: 100, reason: 'Level completed', created_at: '2025-06-10T10:00:00Z' }] },
    })
  ),
  http.get(`${API}/gamification/coins/history/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { results: [] },
    })
  ),
];

// ── Progress ───────────────────────────────────────────────────
const progressHandlers = [
  http.get(`${API}/progress/summary/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        levels_completed: 5,
        total_levels: 100,
        completion_percentage: 5.0,
        current_level_id: 6,
        next_level_xp: 2000,
      },
    })
  ),
];

// ── Levels ─────────────────────────────────────────────────────
const levelHandlers = [
  http.get(`${API}/levels/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        results: [
          { id: 1, title: 'SELECT Basics', difficulty: 'beginner', is_unlocked: true, is_boss: false, arc_id: 1 },
          { id: 2, title: 'WHERE Clause', difficulty: 'beginner', is_unlocked: true, is_boss: false, arc_id: 1 },
          { id: 3, title: 'ORDER BY', difficulty: 'beginner', is_unlocked: false, is_boss: false, arc_id: 1 },
        ],
      },
    })
  ),
  http.get(`${API}/levels/arcs/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        results: [
          { id: 1, name: 'Arc I: Foundations', difficulty: 'beginner', level_count: 10 },
        ],
      },
    })
  ),
  http.get(`${API}/levels/:id/`, ({ params }) =>
    HttpResponse.json({
      status: 'success',
      data: {
        id: parseInt(params.id),
        title: `Level ${params.id}`,
        difficulty: 'beginner',
        instructions: 'Write a SELECT query to list all employees.',
        scenario: 'You are hired as a data analyst at Acme Corp.',
        hint_count: 3,
        schema: [{ name: 'employees', columns: [{ name: 'id', type: 'INT', primary_key: true }, { name: 'name', type: 'VARCHAR' }] }],
      },
    })
  ),
];

// ── Sandbox ────────────────────────────────────────────────────
const sandboxHandlers = [
  http.post(`${API}/sandbox/execute/`, async ({ request }) => {
    const { sql } = await request.json();
    if (!sql || sql.trim() === '') {
      return HttpResponse.json({ status: 'error', error: { message: 'SQL is required' } }, { status: 400 });
    }
    return HttpResponse.json({
      status: 'success',
      data: {
        rows: [{ id: 1, name: 'Alice' }, { id: 2, name: 'Bob' }],
        columns: ['id', 'name'],
        row_count: 2,
        execution_time_ms: 12,
      },
    });
  }),
  http.post(`${API}/sandbox/submit/`, async ({ request }) => {
    const { sql } = await request.json();
    const isCorrect = sql?.toLowerCase().includes('select');
    return HttpResponse.json({
      status: 'success',
      data: {
        is_correct: isCorrect,
        feedback: isCorrect ? null : 'Your query does not return the expected result.',
        reward: isCorrect ? { xp_earned: 100, coins_earned: 25 } : null,
      },
    });
  }),
];

// ── AI Tutor ───────────────────────────────────────────────────
const tutorHandlers = [
  http.post(`${API}/ai-tutor/session/`, () =>
    HttpResponse.json({
      status: 'success',
      data: { session_id: 'mock-session-uuid-001', created_at: new Date().toISOString() },
    }, { status: 201 })
  ),
  http.post(`${API}/ai-tutor/chat/`, async ({ request }) => {
    const { message } = await request.json();
    return HttpResponse.json({
      status: 'success',
      data: {
        response: `That's a great question about "${message.slice(0, 30)}". What do you think happens when...?`,
        session_id: 'mock-session-uuid-001',
      },
    });
  }),
];

// ── Achievements ───────────────────────────────────────────────
const achievementHandlers = [
  http.get(`${API}/achievements/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        results: [
          { id: 1, name: 'First Blood', description: 'Complete your first level', icon: '🎯', is_earned: true, tier: 'bronze', category: 'progress', reward_xp: 50, earned_at: '2025-06-01T12:00:00Z', is_secret: false },
          { id: 2, name: 'Hot Streak', description: 'Maintain a 7-day streak', icon: '🔥', is_earned: false, tier: 'silver', category: 'streak', reward_xp: 200, is_secret: false },
          { id: 3, name: 'The Shadow', description: 'Secret achievement', icon: '🔮', is_earned: false, tier: 'gold', category: 'secret', reward_xp: 500, is_secret: true },
        ],
      },
    })
  ),
];

// ── Challenges ─────────────────────────────────────────────────
const challengeHandlers = [
  http.get(`${API}/challenges/today/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        id: 1,
        title: 'Complete 3 Levels Today',
        description: 'Finish 3 levels to earn bonus XP',
        target_count: 3,
        current_count: 1,
        xp_multiplier: 2.0,
        coin_multiplier: 1.5,
        is_completed: false,
        completed_dates: ['2025-06-09'],
      },
    })
  ),
];

// ── Leaderboards ───────────────────────────────────────────────
const leaderboardHandlers = [
  http.get(`${API}/leaderboards/:slug/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        results: [
          { user_id: 1, username: 'sqlNinja', score: 14520, rank: 1, rank_change: 2 },
          { user_id: 2, username: 'darkQuery', score: 12380, rank: 2, rank_change: -1 },
          { user_id: 3, username: 'testuser', score: 1500, rank: 3, rank_change: 0 },
        ],
      },
    })
  ),
];

// ── Notifications ──────────────────────────────────────────────
const notificationHandlers = [
  http.get(`${API}/notifications/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        results: [
          { id: 1, title: 'XP Earned!', message: 'You earned 100 XP for completing Level 1.', notification_type: 'xp_reward', is_read: false, created_at: new Date().toISOString() },
          { id: 2, title: 'Badge Unlocked', message: 'First Blood badge unlocked!', notification_type: 'badge_unlock', is_read: true, created_at: new Date().toISOString() },
        ],
        unread_count: 1,
      },
    })
  ),
  http.post(`${API}/notifications/:id/read/`, () =>
    HttpResponse.json({ status: 'success', data: {} })
  ),
  http.post(`${API}/notifications/read-all/`, () =>
    HttpResponse.json({ status: 'success', data: { updated: 5 } })
  ),
];

// ── Analytics ──────────────────────────────────────────────────
const analyticsHandlers = [
  http.get(`${API}/analytics/dashboard/`, () =>
    HttpResponse.json({
      status: 'success',
      data: {
        total_xp: 1500,
        levels_completed: 5,
        total_time_spent_minutes: 120,
        success_rate: 80,
        platform_level: 3,
        next_level_xp: 2000,
        xp_history: [
          { date: 'Mon', xp: 120, time_spent: 25 },
          { date: 'Tue', xp: 240, time_spent: 45 },
        ],
        recent_activity: [
          { description: 'Completed Level 1', xp_earned: 100, created_at: new Date().toISOString() },
        ],
      },
    })
  ),
];

export const handlers = [
  ...authHandlers,
  ...profileHandlers,
  ...gamificationHandlers,
  ...progressHandlers,
  ...levelHandlers,
  ...sandboxHandlers,
  ...tutorHandlers,
  ...achievementHandlers,
  ...challengeHandlers,
  ...leaderboardHandlers,
  ...notificationHandlers,
  ...analyticsHandlers,
];
