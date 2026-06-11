import client from './client';

export const getLeaderboard = (slug, params) => client.get(`/leaderboards/${slug}/`, { params });
