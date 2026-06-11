/**
 * E2E — Level Solving Workflow
 * Mocks API responses to test navigating to a level, using the SQL sandbox, and submitting a solution.
 */
import { test, expect } from '@playwright/test';

test.describe('Level Solving Workflow', () => {
  test.beforeEach(async ({ page }) => {
    // 1. Mock Authentication (simulate already logged in)
    await page.addInitScript(() => {
      window.localStorage.setItem('auth-storage', JSON.stringify({
        state: {
          accessToken: 'mock-token',
          isAuthenticated: true,
          user: { id: 1, username: 'testuser' }
        },
        version: 0
      }));
    });

    // 2. Mock Global Data (Profile, Wallet, etc.)
    await page.route('**/api/v1/profile/me/', async (route) => {
      await route.fulfill({ status: 200, json: { status: 'success', data: { id: 1, preferences: {} } } });
    });
    await page.route('**/api/v1/gamification/wallet/', async (route) => {
      await route.fulfill({ status: 200, json: { status: 'success', data: { xp_balance: 100, coin_balance: 50 } } });
    });
    await page.route('**/api/v1/notifications/', async (route) => {
      await route.fulfill({ status: 200, json: { status: 'success', data: { results: [], unread_count: 0 } } });
    });
    
    // 3. Mock Level Detail
    await page.route('**/api/v1/levels/1/', async (route) => {
      await route.fulfill({
        status: 200,
        json: {
          status: 'success',
          data: {
            id: 1,
            title: 'SELECT Basics',
            instructions: 'Write a query to select all employees.',
            schema: [{ name: 'employees', columns: [{ name: 'id', type: 'INT' }, { name: 'name', type: 'VARCHAR' }] }],
            hint_count: 1
          }
        }
      });
    });

    // 4. Mock SQL Execution
    await page.route('**/api/v1/sandbox/execute/', async (route) => {
      await route.fulfill({
        status: 200,
        json: {
          status: 'success',
          data: {
            rows: [{ id: 1, name: 'Alice' }, { id: 2, name: 'Bob' }],
            columns: ['id', 'name'],
            row_count: 2,
            execution_time_ms: 10
          }
        }
      });
    });

    // 5. Mock Solution Submission
    await page.route('**/api/v1/sandbox/submit/', async (route) => {
      await route.fulfill({
        status: 200,
        json: {
          status: 'success',
          data: {
            is_correct: true,
            reward: { xp_earned: 100, coins_earned: 25 }
          }
        }
      });
    });

    await page.goto('/levels/1');
  });

  test('displays level instructions and schema', async ({ page }) => {
    // Instructions
    await expect(page.getByText('Write a query to select all employees.')).toBeVisible();
    
    // Schema panel
    await expect(page.getByText('employees')).toBeVisible();
    await expect(page.getByText('VARCHAR')).toBeVisible();
  });

  test('executes SQL and displays results in grid', async ({ page }) => {
    // We can't easily type into Monaco editor via Playwright without advanced locators,
    // but the app might have a "Run Code" button that sends whatever is in the editor.
    // For this test, we just click Run and ensure the mocked execute response populates the grid.
    const runBtn = page.getByRole('button', { name: /run/i });
    await expect(runBtn).toBeVisible();
    await runBtn.click();

    // Verify results grid displays the mocked columns and rows
    await expect(page.getByText('Alice')).toBeVisible();
    await expect(page.getByText('Bob')).toBeVisible();
    await expect(page.getByText('2 rows')).toBeVisible();
  });

  test('submits solution and shows success modal', async ({ page }) => {
    const submitBtn = page.getByRole('button', { name: /submit/i });
    await expect(submitBtn).toBeVisible();
    await submitBtn.click();

    // The success modal/dialog should appear
    await expect(page.getByText(/level complete/i)).toBeVisible();
    
    // Verify rewards are displayed
    await expect(page.getByText('+100 XP')).toBeVisible();
  });
});
