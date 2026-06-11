import client from './client';

export const getProfile = () => client.get('/profile/me/');
export const updateProfile = (data) => client.patch('/profile/me/', data);
