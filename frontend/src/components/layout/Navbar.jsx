import React from 'react';
import { Link } from 'react-router-dom';
import { useProfileStore } from '../../store/profileStore';
import { useNotificationStore } from '../../store/notificationStore';
import { useTheme } from '../../context/ThemeContext';
import { PATHS } from '../../routes/paths';

/**
 * Sticky top navigation header.
 * Displays platform branding, theme toggle controls, notifications badge,
 * and current user avatar metadata.
 */
export default function Navbar({ onToggleMenu }) {
  const profile = useProfileStore((state) => state.profile);
  const unreadCount = useNotificationStore((state) => state.unreadCount);
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="sticky top-0 z-40 h-16 w-full border-b border-zinc-800 bg-zinc-950/80 backdrop-blur-md px-4 md:px-6 flex items-center justify-between select-none">
      {/* Brand Logo & Title */}
      <div className="flex items-center gap-3">
        {/* Mobile menu toggle button */}
        <button
          type="button"
          onClick={onToggleMenu}
          className="md:hidden p-2 rounded-lg text-zinc-400 hover:bg-zinc-900 hover:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-zinc-700"
          aria-label="Open navigation menu"
        >
          <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
        
        <Link to={PATHS.dashboard} className="flex items-center gap-2">
          <span className="font-display font-black text-xl tracking-tight text-brand-emerald">
            SQL<span className="text-zinc-100">Mentor</span>
          </span>
        </Link>
      </div>

      {/* Right control widgets */}
      <div className="flex items-center gap-4">
        {/* Dark Mode toggle control */}
        <button
          type="button"
          onClick={toggleTheme}
          className="p-2 rounded-lg text-zinc-400 hover:bg-zinc-900 hover:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-zinc-700"
          aria-label="Toggle interface theme"
        >
          {theme === 'dark' ? (
            <svg className="w-5 h-5 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364-6.364l-.707.707M6.343 17.657l-.707.707m0-12.728l.707.707m12.728 12.728l.707.707M12 8a4 4 0 100 8 4 4 0 000-8z" />
            </svg>
          ) : (
            <svg className="w-5 h-5 text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
            </svg>
          )}
        </button>

        {/* Notifications list trigger link */}
        <Link
          to={PATHS.notifications}
          className="relative p-2 rounded-lg text-zinc-400 hover:bg-zinc-900 hover:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-zinc-700"
          aria-label={`View notifications, ${unreadCount} unread`}
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
          </svg>
          {unreadCount > 0 && (
            <span className="absolute top-1.5 right-1.5 w-4.5 h-4.5 bg-red-500 text-white rounded-full flex items-center justify-center text-[10px] font-bold ring-2 ring-zinc-950">
              {unreadCount > 99 ? '99+' : unreadCount}
            </span>
          )}
        </Link>

        {/* Profile Avatar widget */}
        <Link to={PATHS.profile} className="flex items-center gap-2 group focus:outline-none">
          <div className="w-8 h-8 rounded-full bg-zinc-800 border border-zinc-700 overflow-hidden group-hover:border-brand-emerald focus:ring-2 focus:ring-brand-emerald transition-colors shrink-0">
            {profile?.avatar_url ? (
              <img src={profile.avatar_url} alt={profile.display_name || 'User avatar'} className="w-full h-full object-cover" />
            ) : (
              <svg className="w-full h-full text-zinc-500 p-1" fill="currentColor" viewBox="0 0 24 24">
                <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
              </svg>
            )}
          </div>
          <span className="hidden sm:inline text-sm font-medium text-zinc-300 group-hover:text-zinc-100 transition-colors">
            {profile?.display_name || 'Apprentice'}
          </span>
        </Link>
      </div>
    </header>
  );
}
