import React from 'react';

/**
 * Reusable animated Spinner component styled with Tailwind CSS.
 * Supports small (sm), medium (md), and large (lg) sizing variables.
 */
export default function Spinner({
  size = 'md',
  className = '',
  ...props
}) {
  const sizes = {
    sm: 'w-4 h-4 border-2',
    md: 'w-8 h-8 border-[3px]',
    lg: 'w-12 h-12 border-4',
  };

  return (
    <div
      role="status"
      className={`animate-spin rounded-full border-zinc-800 border-t-brand-emerald ${sizes[size]} ${className}`}
      {...props}
    >
      <span className="sr-only">Loading...</span>
    </div>
  );
}
