import client from './client';

export const getTodayChallenge = () => client.get('/challenges/today/');
