import client from './client';

export const getDashboardAnalytics = () => client.get('/analytics/dashboard/');
