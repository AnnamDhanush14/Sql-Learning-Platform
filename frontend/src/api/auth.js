import client from './client';
import { ENDPOINTS } from './endpoints';

/**
 * Dispatches credentials to login endpoint.
 * @param {Object} credentials Username and Password payload
 */
export const login = (credentials) => {
  return client.post(ENDPOINTS.auth.login, credentials);
};

/**
 * Dispatches registration credentials.
 * @param {Object} data Registration credentials payload
 */
export const register = (data) => {
  return client.post(ENDPOINTS.auth.register, data);
};

/**
 * Revokes refresh token session and logs out user.
 */
export const logout = () => {
  return client.post(ENDPOINTS.auth.logout);
};

/**
 * Rotates the HttpOnly refresh token cookie.
 */
export const refreshToken = () => {
  return client.post(ENDPOINTS.auth.refresh);
};

/**
 * Retrieves the currently logged in user profile details.
 */
export const getCurrentUser = () => {
  return client.get(ENDPOINTS.profile.me);
};
