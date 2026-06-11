/**
 * E2E — Authentication (Login & Register)
 * Mocks API responses to test frontend routing, state management, and validation.
 */
import { test, expect } from '@playwright/test';

test.describe('Authentication Flow', () => {

  test.describe('Login', () => {
    test.beforeEach(async ({ page }) => {
      // Intercept the login API call
      await page.route('**/api/v1/auth/login/', async (route) => {
        const request = route.request();
        const postData = JSON.parse(request.postData() || '{}');

        if (postData.username === 'testuser' && postData.password === 'pass123') {
          await route.fulfill({
            status: 200,
            contentType: 'application/json',
            body: JSON.stringify({
              status: 'success',
              data: {
                access_token: 'mock-token',
                user: { id: 1, username: 'testuser' }
              }
            })
          });
        } else {
          await route.fulfill({
            status: 401,
            contentType: 'application/json',
            body: JSON.stringify({
              status: 'error',
              error: { message: 'Invalid credentials' }
            })
          });
        }
      });

      // Intercept profile fetch that happens post-login
      await page.route('**/api/v1/profile/me/', async (route) => {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            status: 'success',
            data: { id: 1, username: 'testuser', display_name: 'Test User' }
          })
        });
      });

      // Intercept notification fetch
      await page.route('**/api/v1/notifications/', async (route) => {
        await route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({
            status: 'success',
            data: { results: [], unread_count: 0 }
          })
        });
      });

      await page.goto('/login');
    });

    test('shows validation errors for empty fields', async ({ page }) => {
      await page.click('button[type="submit"]');
      await expect(page.getByText(/username.*required/i)).toBeVisible();
    });

    test('shows error toast on invalid credentials', async ({ page }) => {
      await page.fill('input[name="username"]', 'wrong');
      await page.fill('input[name="password"]', 'wrong');
      await page.click('button[type="submit"]');
      
      // We expect the toast or inline error to appear
      await expect(page.getByText(/invalid credentials/i)).toBeVisible();
    });

    test('navigates to dashboard on successful login', async ({ page }) => {
      await page.fill('input[name="username"]', 'testuser');
      await page.fill('input[name="password"]', 'pass123');
      await page.click('button[type="submit"]');
      
      // Should redirect to dashboard
      await expect(page).toHaveURL(/dashboard/);
      // Dashboard should display welcome message
      await expect(page.getByText(/welcome back/i)).toBeVisible();
    });
  });

  test.describe('Register', () => {
    test.beforeEach(async ({ page }) => {
      await page.route('**/api/v1/auth/register/', async (route) => {
        await route.fulfill({
          status: 201,
          contentType: 'application/json',
          body: JSON.stringify({
            status: 'success',
            data: { message: 'Account created successfully' }
          })
        });
      });

      await page.goto('/register');
    });

    test('navigates to login on successful registration', async ({ page }) => {
      await page.fill('input[name="username"]', 'newuser');
      await page.fill('input[name="email"]', 'new@example.com');
      await page.fill('input[name="password"]', 'StrongPass123!');
      await page.fill('input[name="confirmPassword"]', 'StrongPass123!');
      
      await page.click('button[type="submit"]');
      
      // Successful registration should show toast and redirect to login
      await expect(page).toHaveURL(/login/);
      await expect(page.getByText(/successfully/i)).toBeVisible();
    });
  });

});
