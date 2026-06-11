export const ENDPOINTS = {
  auth: {
    login: '/auth/login/',
    register: '/auth/register/',
    logout: '/auth/logout/',
    refresh: '/auth/token/refresh/',
    passwordChange: '/auth/password/change/',
    passwordResetRequest: '/auth/password/reset-request/',
  },
  profile: {
    me: '/profiles/me/',
  },
  progress: {
    summary: '/progress/summary/',
    unlock: '/progress/unlock/',
  },
  levels: {
    arcs: '/levels/arcs/',
    phases: (arcId) => `/levels/arcs/${arcId}/phases/`,
    list: '/levels/',
    detail: (id) => `/levels/${id}/`,
    hints: (id) => `/levels/${id}/hints/`,
  },
  gamification: {
    xpHistory: '/gamification/xp/',
    coinsHistory: '/gamification/coins/',
  },
  achievements: {
    list: '/achievements/',
    badges: '/achievements/badges/',
  },
  challenges: {
    today: '/challenges/today/',
  },
  leaderboards: {
    standings: (slug) => `/leaderboards/${slug}/`,
  },
  sandbox: {
    execute: '/sandbox/execute/',
    submit: '/sandbox/submit/',
    history: '/sandbox/submissions/',
  },
  aiTutor: {
    session: '/ai-tutor/session/',
    chat: '/ai-tutor/chat/',
    analyze: '/ai-tutor/analyze/',
  },
  notifications: {
    list: '/notifications/',
    read: (id) => `/notifications/${id}/read/`,
    readAll: '/notifications/read-all/',
  },
  analytics: {
    dashboard: '/analytics/dashboard/',
  },
};
