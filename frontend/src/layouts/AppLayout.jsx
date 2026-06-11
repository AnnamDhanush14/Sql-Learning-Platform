import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import Sidebar from '../components/layout/Sidebar';
import MobileSidebar from '../components/layout/MobileSidebar';

/**
 * Main application layout container for authenticated pages.
 * Integrates:
 *  - Sticky top Navbar (64px)
 *  - Collapsible desktop Sidebar (hidden on mobile)
 *  - Mobile slide-in drawer Sidebar
 *  - Scrollable main content outlet
 */
export default function AppLayout() {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="app-layout-container">
      {/* Sticky Navbar — passes hamburger toggle handler */}
      <Navbar onToggleMenu={() => setMobileOpen(true)} />

      <div className="app-workspace-body">
        {/* Desktop sidebar — hidden below md breakpoint */}
        <Sidebar />

        {/* Mobile slide-in drawer */}
        <MobileSidebar
          isOpen={mobileOpen}
          onClose={() => setMobileOpen(false)}
        />

        {/* Scrollable page content */}
        <main className="app-content-area scrollbar-thin">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
