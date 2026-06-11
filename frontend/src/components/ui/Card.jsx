import React from 'react';

/**
 * Card component for bounding panels.
 * Exposes composable helpers CardHeader, CardBody, and CardFooter.
 */
export function Card({ children, className = '', ...props }) {
  return (
    <div
      className={`bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden shadow-lg ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({ children, className = '', ...props }) {
  return (
    <div
      className={`px-6 py-4 border-b border-zinc-800 flex items-center justify-between ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardBody({ children, className = '', ...props }) {
  return (
    <div className={`p-6 ${className}`} {...props}>
      {children}
    </div>
  );
}

export function CardFooter({ children, className = '', ...props }) {
  return (
    <div
      className={`px-6 py-4 border-t border-zinc-800 bg-zinc-900/50 flex items-center justify-end ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
