import client from './client';

export const getArcs = () => client.get('/levels/arcs/');
export const getPhases = (arcId) => client.get(`/levels/arcs/${arcId}/phases/`);
export const getLevels = (params) => client.get('/levels/', { params });
export const getLevelDetail = (levelId) => client.get(`/levels/${levelId}/`);
export const unlockHint = (levelId, data) => client.post(`/levels/${levelId}/hints/`, data);
