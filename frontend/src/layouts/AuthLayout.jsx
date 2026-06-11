import React from 'react';
import { Outlet } from 'react-router-dom';

/**
 * Container layout for guest-facing pages (e.g. Login, Register).
 * Contains no UI code and delegates rendering entirely to the nested Outlet.
 */
export default function AuthLayout() {
  return (
    <div className="auth-layout-container">
      <Outlet />
    </div>
  );
}
