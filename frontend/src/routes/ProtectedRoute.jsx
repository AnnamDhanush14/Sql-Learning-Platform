import React from 'react';
import { Navigate, useLocation, Outlet } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { PATHS } from './paths';

/**
 * Route guard that validates user authentication state.
 * If unauthenticated, it redirects the user to the login screen,
 * preserving the attempted location in the route state payload.
 * Supports both children wrapper rendering and nested Outlet rendering.
 */
export default function ProtectedRoute({ children }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  const location = useLocation();

  if (!isAuthenticated) {
    // Redirect to login and save the location state for redirection after login succeeds
    return <Navigate to={PATHS.login} state={{ from: location }} replace />;
  }

  // Render children wrapper if provided, otherwise fallback to nested Outlet router
  return children ? children : <Outlet />;
}
