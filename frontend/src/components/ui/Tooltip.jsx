import React, { useState } from 'react';

/**
 * Reusable accessible Tooltip component.
 * Toggles visibility on mouse hover, focus, and blur actions.
 * Conforms to WAI-ARIA tooltip patterns.
 */
export default function Tooltip({
  children,
  content,
  position = 'top',
  className = '',
  ...props
}) {
  const [isVisible, setIsVisible] = useState(false);

  const show = () => setIsVisible(true);
  const hide = () => setIsVisible(false);

  const positions = {
    top: 'bottom-full left-1/2 -translate-x-1/2 mb-2',
    bottom: 'top-full left-1/2 -translate-x-1/2 mt-2',
    left: 'right-full top-1/2 -translate-y-1/2 mr-2',
    right: 'left-full top-1/2 -translate-y-1/2 ml-2',
  };

  return (
    <div
      className="relative inline-block"
      onMouseEnter={show}
      onMouseLeave={hide}
      onFocus={show}
      onBlur={hide}
      {...props}
    >
      {children}
      {isVisible && content && (
        <div
          role="tooltip"
          className={`absolute z-50 px-2 py-1 text-xs font-medium text-zinc-100 bg-zinc-900 border border-zinc-800 rounded-lg shadow-lg whitespace-nowrap pointer-events-none transition-opacity duration-200 ${positions[position]} ${className}`}
        >
          {content}
        </div>
      )}
    </div>
  );
}
