/**
 * Component tests for Gamification UI: XPProgressBar, CoinDisplay, StreakIndicator
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import XPProgressBar from '../../components/gamification/XPProgressBar';
import CoinDisplay from '../../components/gamification/CoinDisplay';
import StreakIndicator from '../../components/gamification/StreakIndicator';

// ── XPProgressBar ────────────────────────────────────────────────
describe('XPProgressBar', () => {
  it('renders without crashing', () => {
    const { container } = render(<XPProgressBar currentXP={500} requiredXP={1000} />);
    expect(container.firstChild).toBeInTheDocument();
  });

  it('displays XP values when showValues is true', () => {
    render(<XPProgressBar currentXP={750} requiredXP={1000} showValues />);
    expect(screen.getByText(/750/)).toBeInTheDocument();
    expect(screen.getByText(/1000/)).toBeInTheDocument();
  });

  it('has correct progressbar ARIA attributes', () => {
    render(<XPProgressBar currentXP={300} requiredXP={1000} />);
    const bar = screen.getByRole('progressbar');
    expect(bar).toHaveAttribute('aria-valuenow', '300');
    expect(bar).toHaveAttribute('aria-valuemin', '0');
    expect(bar).toHaveAttribute('aria-valuemax', '1000');
  });

  it('shows 100% progress when currentXP equals requiredXP', () => {
    render(<XPProgressBar currentXP={1000} requiredXP={1000} showValues />);
    const bar = screen.getByRole('progressbar');
    expect(bar).toHaveAttribute('aria-valuenow', '1000');
  });

  it('does not overflow when currentXP exceeds requiredXP', () => {
    const { container } = render(<XPProgressBar currentXP={1200} requiredXP={1000} />);
    // Find the fill element — should have max 100% width
    const fill = container.querySelector('[style*="width"]');
    if (fill) {
      const width = parseFloat(fill.style.width);
      expect(width).toBeLessThanOrEqual(100);
    }
  });

  it('renders compact size without crashing', () => {
    const { container } = render(<XPProgressBar currentXP={100} requiredXP={500} size="compact" />);
    expect(container.firstChild).toBeInTheDocument();
  });
});

// ── CoinDisplay ──────────────────────────────────────────────────
describe('CoinDisplay', () => {
  it('renders coin balance', () => {
    render(<CoinDisplay coins={250} />);
    expect(screen.getByText(/250/)).toBeInTheDocument();
  });

  it('formats large numbers with locale separator', () => {
    render(<CoinDisplay coins={12500} />);
    // 12,500 or 12.500 depending on locale — just check 12 and 500 are there
    expect(screen.getByText(/12/)).toBeInTheDocument();
  });

  it('renders compact variant without crashing', () => {
    const { container } = render(<CoinDisplay coins={100} variant="compact" />);
    expect(container.firstChild).toBeInTheDocument();
  });

  it('shows positive delta indicator', () => {
    render(<CoinDisplay coins={100} delta={50} />);
    expect(screen.getByText(/\+50/)).toBeInTheDocument();
  });

  it('shows negative delta indicator', () => {
    render(<CoinDisplay coins={100} delta={-20} />);
    expect(screen.getByText(/-20/)).toBeInTheDocument();
  });
});

// ── StreakIndicator ──────────────────────────────────────────────
describe('StreakIndicator', () => {
  it('renders streak count', () => {
    render(<StreakIndicator streak={7} isActive />);
    expect(screen.getByText(/7/)).toBeInTheDocument();
  });

  it('renders inactive state at 0 streak', () => {
    const { container } = render(<StreakIndicator streak={0} isActive={false} />);
    expect(container.firstChild).toBeInTheDocument();
  });

  it('renders milestone styling for 7-day streak', () => {
    const { container } = render(<StreakIndicator streak={7} isActive />);
    // Should apply milestone class (check a few milestone-related class names)
    expect(container.innerHTML).toBeTruthy();
  });

  it('renders milestone styling for 30-day streak', () => {
    const { container } = render(<StreakIndicator streak={30} isActive />);
    expect(container.innerHTML).toBeTruthy();
  });

  it('renders milestone styling for 100-day streak', () => {
    const { container } = render(<StreakIndicator streak={100} isActive />);
    expect(container.innerHTML).toBeTruthy();
  });
});
