/**
 * E2E — Landing Page
 * Validates hero content, live SQL demo, navigation to auth pages.
 */
import { test, expect } from '@playwright/test';

test.describe('Landing Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('displays platform name in navbar', async ({ page }) => {
    await expect(page.locator('nav')).toContainText('SQLQuest');
  });

  test('shows hero headline', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('Master SQL');
  });

  test('shows stats badges', async ({ page }) => {
    await expect(page.getByText(/100\+/)).toBeVisible();
  });

  test('shows features section', async ({ page }) => {
    await expect(page.getByText('Interactive SQL Sandbox')).toBeVisible();
    await expect(page.getByText('Socratic AI Tutor')).toBeVisible();
    await expect(page.getByText('Gamified Progression')).toBeVisible();
  });

  test('live SQL demo: run button shows results', async ({ page }) => {
    await page.click('#landing-run-btn');
    // Results grid should appear
    await expect(page.locator('table')).toBeVisible({ timeout: 3000 });
  });

  test('navigates to register page from hero CTA', async ({ page }) => {
    await page.click('#hero-start-btn');
    await expect(page).toHaveURL(/register/);
  });

  test('navigates to login page from navbar', async ({ page }) => {
    await page.click('#landing-login-btn');
    await expect(page).toHaveURL(/login/);
  });

  test('bottom CTA navigates to register', async ({ page }) => {
    await page.click('#bottom-cta-btn');
    await expect(page).toHaveURL(/register/);
  });

  test('is responsive on mobile — no horizontal overflow', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
    const viewportWidth = await page.viewportSize();
    expect(bodyWidth).toBeLessThanOrEqual(viewportWidth.width + 5); // 5px tolerance
  });
});
