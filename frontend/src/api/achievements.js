import client from './client';

export const getAchievements = () => client.get('/achievements/');
export const getBadges = () => client.get('/achievements/badges/');
