import client from './client';

export const startSession = (data) => client.post('/ai-tutor/session/', data);
export const postMessage = (data) => client.post('/ai-tutor/chat/', data);
export const triggerAnalysis = (data) => client.post('/ai-tutor/analyze/', data);
