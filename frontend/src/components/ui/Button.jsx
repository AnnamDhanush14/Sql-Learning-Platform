import React from 'react';
import Spinner from './Spinner';

/**
 * Reusable Button component styled with Tailwind CSS.
 * Supports primary, secondary, outline, danger, and ghost variants.
 * Handles disabled/loading states and ARIA attributes for accessibility.
 */
export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  disabled = false,
  fullWidth = false,
  className = '',
  type = 'button',
  ...props
}) {
  const baseStyles = 'inline-flex items-center justify-center font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none';
  
  const variants = {
    primary: 'bg-brand-emerald text-white hover:bg-emerald-600 focus:ring-emerald-500 focus:ring-offset-zinc-950',
    secondary: 'bg-zinc-800 text-zinc-100 hover:bg-zinc-700 focus:ring-zinc-600 focus:ring-offset-zinc-950',
    outline: 'border border-zinc-700 bg-transparent text-zinc-300 hover:bg-zinc-800 focus:ring-zinc-600 focus:ring-offset-zinc-950',
    danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500 focus:ring-offset-zinc-950',
    ghost: 'bg-transparent text-zinc-400 hover:bg-zinc-800 hover:text-zinc-100 focus:ring-zinc-700 focus:ring-offset-zinc-950',
  };

  const sizes = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2 text-sm',
    lg: 'px-5 py-2.5 text-base',
  };

  const widthStyle = fullWidth ? 'w-full' : '';
  const isDisabled = disabled || isLoading;

  return (
    <button
      type={type}
      className={`${baseStyles} ${variants[variant]} ${sizes[size]} ${widthStyle} ${className}`}
      disabled={isDisabled}
      aria-disabled={isDisabled}
      aria-live={isLoading ? 'polite' : 'off'}
      {...props}
    >
      {isLoading && <Spinner size="sm" className="mr-2 text-current" />}
      {children}
    </button>
  );
}
