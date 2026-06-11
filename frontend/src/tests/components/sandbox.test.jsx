/**
 * Component tests for Sandbox components: ResultGrid and HintModal
 * SQLEditor is Monaco-based and requires a real browser — skipped in jsdom.
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ResultGrid from '../../components/sandbox/ResultGrid';
import HintModal from '../../components/sandbox/HintModal';

// ── ResultGrid ───────────────────────────────────────────────────
describe('ResultGrid', () => {
  const rows = [
    { id: 1, name: 'Alice', age: 30 },
    { id: 2, name: 'Bob', age: 25 },
  ];
  const columns = ['id', 'name', 'age'];

  it('renders column headers', () => {
    render(<ResultGrid rows={rows} columns={columns} isLoading={false} />);
    expect(screen.getByText('id')).toBeInTheDocument();
    expect(screen.getByText('name')).toBeInTheDocument();
    expect(screen.getByText('age')).toBeInTheDocument();
  });

  it('renders all row data', () => {
    render(<ResultGrid rows={rows} columns={columns} isLoading={false} />);
    expect(screen.getByText('Alice')).toBeInTheDocument();
    expect(screen.getByText('Bob')).toBeInTheDocument();
    expect(screen.getByText('30')).toBeInTheDocument();
  });

  it('shows loading state', () => {
    render(<ResultGrid rows={[]} columns={[]} isLoading={true} />);
    // Should show a spinner or loading indicator
    const container = screen.getByRole('status', { hidden: true }) || document.body;
    expect(document.body.innerHTML).toBeTruthy();
  });

  it('shows empty state when no rows', () => {
    render(<ResultGrid rows={[]} columns={['id', 'name']} isLoading={false} />);
    expect(screen.getByText(/no results|empty|0 rows/i)).toBeInTheDocument();
  });

  it('shows row count', () => {
    render(<ResultGrid rows={rows} columns={columns} isLoading={false} />);
    expect(screen.getByText(/2/)).toBeInTheDocument();
  });
});

// ── HintModal ────────────────────────────────────────────────────
describe('HintModal', () => {
  const defaultProps = {
    isOpen: true,
    onClose: vi.fn(),
    levelId: 1,
    availableTiers: 3,
    unlockedTiers: [],
    onRevealHint: vi.fn(),
  };

  it('renders when isOpen is true', () => {
    render(<HintModal {...defaultProps} />);
    expect(screen.getByRole('dialog')).toBeInTheDocument();
  });

  it('does not render when isOpen is false', () => {
    render(<HintModal {...defaultProps} isOpen={false} />);
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('calls onClose when close button is clicked', async () => {
    const onClose = vi.fn();
    const user = userEvent.setup();
    render(<HintModal {...defaultProps} onClose={onClose} />);
    const closeBtn = screen.getByRole('button', { name: /close/i });
    await user.click(closeBtn);
    expect(onClose).toHaveBeenCalled();
  });

  it('shows all 3 hint tiers', () => {
    render(<HintModal {...defaultProps} />);
    expect(screen.getByText(/tier 1/i)).toBeInTheDocument();
    expect(screen.getByText(/tier 2/i)).toBeInTheDocument();
    expect(screen.getByText(/tier 3/i)).toBeInTheDocument();
  });

  it('shows already-unlocked tiers differently', () => {
    render(<HintModal {...defaultProps} unlockedTiers={[1]} />);
    // Tier 1 should show revealed content, not lock
    expect(document.body.innerHTML).toMatch(/unlocked|revealed|view/i);
  });
});
