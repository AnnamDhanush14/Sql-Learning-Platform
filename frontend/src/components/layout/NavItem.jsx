import React from 'react';
import { NavLink } from 'react-router-dom';

/**
 * Reusable NavItem navigation component using React Router NavLink.
 * Automatically handles active routing highlighting, collapsible layouts,
 * hover enhancements, and focus styling.
 */
export default function NavItem({
  to,
  icon: Icon,
  label,
  collapsed = false,
  className = '',
  ...props
}) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) => `
        flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all group focus:outline-none focus:ring-2 focus:ring-brand-emerald/50
        ${isActive 
          ? 'bg-zinc-900 text-brand-emerald font-semibold shadow-sm border border-zinc-800/80' 
          : 'text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900/40'
        }
        ${collapsed ? 'justify-center px-2' : ''}
        ${className}
      `}
      {...props}
    >
      {({ isActive }) => (
        <>
          {Icon && (
            <Icon 
              className={`w-5 h-5 transition-transform group-hover:scale-110 shrink-0
                ${isActive ? 'text-brand-emerald' : 'text-zinc-400 group-hover:text-zinc-100'}
              `} 
            />
          )}
          {!collapsed && <span className="truncate">{label}</span>}
        </>
      )}
    </NavLink>
  );
}
