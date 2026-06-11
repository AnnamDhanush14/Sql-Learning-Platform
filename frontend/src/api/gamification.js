import client from './client';

export const getXPHistory = (params) => client.get('/gamification/xp/history/', { params });
export const getCoinsHistory = (params) => client.get('/gamification/coins/history/', { params });
