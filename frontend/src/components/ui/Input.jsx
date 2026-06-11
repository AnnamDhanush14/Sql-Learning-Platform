import React, { forwardRef, useId } from 'react';

/**
 * Accessible text input wrapper component.
 * Supports helperText, validation error blocks, required indicators, and ref-forwarding.
 */
const Input = forwardRef(({
  label,
  helperText,
  error,
  disabled = false,
  required = false,
  className = '',
  type = 'text',
  ...props
}, ref) => {
  const id = useId();
  const helperId = `${id}-helper`;
  const errorId = `${id}-error`;

  const inputStyles = `w-full px-3 py-2 text-sm bg-zinc-950 border rounded-lg text-zinc-100 placeholder-zinc-500 focus:outline-none focus:ring-2 disabled:opacity-50 disabled:bg-zinc-900/50 disabled:pointer-events-none transition-colors
    ${error 
      ? 'border-red-500 focus:ring-red-500/20 focus:border-red-500' 
      : 'border-zinc-800 focus:ring-brand-emerald/20 focus:border-brand-emerald'
    }
  `;

  return (
    <div className="w-full flex flex-col gap-1.5">
      {label && (
        <label
          htmlFor={id}
          className="text-xs font-semibold text-zinc-400 select-none"
        >
          {label}
          {required && <span className="text-red-500 ml-0.5">*</span>}
        </label>
      )}
      
      <input
        id={id}
        ref={ref}
        type={type}
        disabled={disabled}
        required={required}
        className={`${inputStyles} ${className}`}
        aria-describedby={`${helperText ? helperId : ''} ${error ? errorId : ''}`.trim() || undefined}
        aria-invalid={!!error}
        {...props}
      />

      {error && (
        <span
          id={errorId}
          className="text-xs text-red-500 font-medium animate-pulse"
          role="alert"
        >
          {error}
        </span>
      )}

      {helperText && !error && (
        <span
          id={helperId}
          className="text-xs text-zinc-500"
        >
          {helperText}
        </span>
      )}
    </div>
  );
});

Input.displayName = 'Input';

export default Input;
