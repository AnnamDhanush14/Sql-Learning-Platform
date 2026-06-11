import React, { useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import NavItem from './NavItem';
import { NAV_ITEMS } from './Sidebar';

/**
 * Slide-in drawer navigation sidebar for mobile viewports.
 * Closes automatically on route changes or when the backdrop is clicked.
 */
export default function MobileSidebar({ open, onClose }) {
  const location = useLocation();

  // Close drawer on path modifications
  useEffect(() => {
    if (open) {
      onClose();
    }
  }, [location.pathname]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 md:hidden flex select-none">
      {/* Backdrop overlay trigger */}
      <div 
        className="fixed inset-0 bg-black/60 backdrop-blur-sm transition-opacity duration-300"
        onClick={onClose}
        aria-hidden="true"
      />
      
      {/* Drawer box */}
      <aside 
        className="relative w-64 max-w-[80vw] bg-zinc-950 border-r border-zinc-800 h-full p-4 flex flex-col gap-4 shadow-2xl animate-in slide-in-from-left duration-300"
        role="navigation"
        aria-label="Mobile Navigation Drawer"
      >
        <div className="flex items-center justify-between pb-4 border-b border-zinc-800">
          <span className="font-display font-black text-lg tracking-tight text-brand-emerald">Navigation</span>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-zinc-400 hover:bg-zinc-900 hover:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-zinc-700"
            aria-label="Close menu"
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto flex flex-col gap-1.5 scrollbar-none">
          {NAV_ITEMS.map((item) => (
            <NavItem
              key={item.to}
              to={item.to}
              icon={item.icon}
              label={item.label}
              onClick={onClose}
            />
          ))}
        </nav>
      </aside>
    </div>
  );
}
