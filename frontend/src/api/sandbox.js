import client from './client';

export const executeQuery = (data) => client.post('/sandbox/execute/', data);
export const submitSolution = (data) => client.post('/sandbox/submit/', data);
export const getSubmissionHistory = (params) => client.get('/sandbox/history/', { params });
