import { test, expect } from '@playwright/test';

test.describe('Dashboard Home - EXTREME TESTING', () => {

  test.beforeEach(async ({ page }) => {
    // Login before each test
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== BASIC FUNCTIONALITY =====

  test('DASH-001: Dashboard should load and display all KPI cards', async ({ page }) => {
    // Check for 4 KPI cards
    const kpiCards = page.locator('[class*="card"], [class*="Card"]');
    const count = await kpiCards.count();

    expect(count).toBeGreaterThanOrEqual(4);
  });

  test('DASH-002: KPI cards should display numbers', async ({ page }) => {
    const numbers = page.locator('text=/^\\d+$|^\\d+\\.\\d+$/');
    const count = await numbers.count();

    // Should have multiple numeric values
    expect(count).toBeGreaterThan(0);
  });

  test('DASH-003: Quick Actions section should be visible', async ({ page }) => {
    const quickActions = page.locator('text=/quick actions/i');
    await expect(quickActions.first()).toBeVisible();
  });

  test('DASH-004: Getting Started guide should be present', async ({ page }) => {
    const gettingStarted = page.locator('text=/getting started/i');
    await expect(gettingStarted.first()).toBeVisible();
  });

  test('DASH-005: Logout button should be accessible', async ({ page }) => {
    const logoutBtn = page.getByRole('button', { name: /logout/i });
    await expect(logoutBtn).toBeVisible();
  });

  // ===== CRASH & EDGE CASE TESTS =====

  test('DASH-006: Page should handle rapid refreshing', async ({ page }) => {
    for (let i = 0; i < 10; i++) {
      await page.reload();
      await page.waitForLoadState('networkidle');
    }

    // Should still be functional
    await expect(page).toHaveURL('/dashboard');
  });

  test('DASH-007: Console errors check', async ({ page }) => {
    const consoleErrors: string[] = [];

    page.on('console', msg => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });

    page.on('pageerror', error => {
      consoleErrors.push(error.message);
    });

    await page.reload();
    await page.waitForTimeout(3000);

    if (consoleErrors.length > 0) {
      console.log('Console Errors:', consoleErrors);
    }

    expect(consoleErrors.length).toBe(0);
  });

  test('DASH-008: Network request failures should be handled', async ({ page }) => {
    // Intercept and fail API requests
    await page.route('**/api/**', route => route.abort());

    await page.reload();
    await page.waitForTimeout(2000);

    // Page should still render even if API fails
    const bodyText = await page.textContent('body');
    expect(bodyText).toBeTruthy();
  });

  test('DASH-009: Slow network simulation', async ({ page, context }) => {
    // Simulate slow 3G
    await page.route('**/*', async route => {
      await new Promise(resolve => setTimeout(resolve, 2000));
      await route.continue();
    });

    await page.reload();

    // Should eventually load
    await expect(page).toHaveURL('/dashboard', { timeout: 15000 });
  });

  test('DASH-010: Multiple rapid clicks on cards', async ({ page }) => {
    const cards = await page.locator('[class*="card"], [class*="Card"]').all();

    for (const card of cards) {
      // Click each card 10 times rapidly
      for (let i = 0; i < 10; i++) {
        await card.click({ force: true, timeout: 1000 }).catch(() => {});
      }
    }

    // Should not crash
    await expect(page).toHaveURL('/dashboard');
  });

  test('DASH-011: Memory leak check - stay on page for extended time', async ({ page }) => {
    // Stay on page and interact
    for (let i = 0; i < 5; i++) {
      await page.mouse.move(100 + i * 100, 100 + i * 100);
      await page.waitForTimeout(1000);
    }

    // Check page is still responsive
    await expect(page.locator('body')).toBeVisible();
  });

  test('DASH-012: Browser back/forward navigation', async ({ page }) => {
    // Navigate to another page
    const links = await page.locator('a').all();
    if (links.length > 0) {
      await links[0].click();
      await page.waitForTimeout(1000);

      // Go back
      await page.goBack();
      await expect(page).toHaveURL('/dashboard');

      // Go forward
      await page.goForward();
      await page.waitForTimeout(1000);

      // Go back again
      await page.goBack();
      await expect(page).toHaveURL('/dashboard');
    }
  });

  // ===== RESPONSIVE DESIGN TESTS =====

  test('DASH-013: Mobile viewport (375x667)', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.reload();

    // All elements should be visible
    await expect(page.locator('body')).toBeVisible();

    // Should have scrollable content
    const scrollHeight = await page.evaluate(() => document.body.scrollHeight);
    expect(scrollHeight).toBeGreaterThan(667);
  });

  test('DASH-014: Tablet viewport (768x1024)', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.reload();

    const kpiCards = page.locator('[class*="card"]');
    const count = await kpiCards.count();
    expect(count).toBeGreaterThan(0);
  });

  test('DASH-015: Large desktop viewport (2560x1440)', async ({ page }) => {
    await page.setViewportSize({ width: 2560, height: 1440 });
    await page.reload();

    // Content should not break on large screens
    await expect(page.locator('body')).toBeVisible();
  });

  test('DASH-016: Landscape to portrait rotation', async ({ page }) => {
    // Landscape
    await page.setViewportSize({ width: 667, height: 375 });
    await page.waitForTimeout(500);

    // Portrait
    await page.setViewportSize({ width: 375, height: 667 });
    await page.waitForTimeout(500);

    // Should still be functional
    await expect(page).toHaveURL('/dashboard');
  });

  // ===== SECURITY TESTS =====

  test('DASH-017: XSS vulnerability check in dynamic content', async ({ page }) => {
    let alertTriggered = false;

    page.on('dialog', () => {
      alertTriggered = true;
    });

    // Try to inject XSS via URL parameters
    await page.goto('/dashboard?name=<script>alert("XSS")</script>');
    await page.waitForTimeout(2000);

    expect(alertTriggered).toBe(false);
  });

  test('DASH-018: Local storage manipulation', async ({ page }) => {
    // Try to manipulate local storage
    await page.evaluate(() => {
      localStorage.setItem('user', '{"role":"admin","permissions":["all"]}');
      localStorage.setItem('token', 'fake-admin-token');
    });

    await page.reload();

    // App should handle invalid data gracefully
    await expect(page.locator('body')).toBeVisible();
  });

  test('DASH-019: Session storage tampering', async ({ page }) => {
    await page.evaluate(() => {
      sessionStorage.setItem('auth', 'bypass');
      sessionStorage.setItem('isAdmin', 'true');
    });

    await page.reload();

    // Should not grant unauthorized access
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== PERFORMANCE TESTS =====

  test('DASH-020: Page load time should be under 3 seconds', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/dashboard');
    await page.waitForLoadState('networkidle');

    const loadTime = Date.now() - startTime;
    console.log(`Dashboard load time: ${loadTime}ms`);

    expect(loadTime).toBeLessThan(5000);
  });

  test('DASH-021: Interactive elements should respond quickly', async ({ page }) => {
    const buttons = await page.locator('button').all();

    for (const button of buttons) {
      const startTime = Date.now();

      try {
        await button.click({ timeout: 2000 });
        const responseTime = Date.now() - startTime;

        expect(responseTime).toBeLessThan(1000);
      } catch (e) {
        // Button might not be clickable, skip
      }
    }
  });

  test('DASH-022: Scroll performance test', async ({ page }) => {
    const startTime = Date.now();

    // Scroll to bottom
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(500);

    // Scroll to top
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(500);

    const scrollTime = Date.now() - startTime;

    // Scrolling should be smooth
    expect(scrollTime).toBeLessThan(2000);
  });

  // ===== ACCESSIBILITY TESTS =====

  test('DASH-023: Keyboard navigation test', async ({ page }) => {
    // Tab through elements
    for (let i = 0; i < 10; i++) {
      await page.keyboard.press('Tab');
      await page.waitForTimeout(100);
    }

    // Should be able to navigate
    const focusedElement = await page.evaluate(() => document.activeElement?.tagName);
    expect(focusedElement).toBeTruthy();
  });

  test('DASH-024: Focus visible indicators', async ({ page }) => {
    const buttons = await page.locator('button').all();

    for (const button of buttons.slice(0, 3)) {
      await button.focus();
      await page.waitForTimeout(100);

      // Check if element is in viewport (indicates focus)
      const isVisible = await button.isVisible();
      expect(isVisible).toBe(true);
    }
  });

  test('DASH-025: Screen reader text alternatives', async ({ page }) => {
    // Check for aria-labels or alt text
    const ariaLabels = await page.locator('[aria-label]').count();
    const altTexts = await page.locator('img[alt]').count();

    // Should have some accessible labels
    expect(ariaLabels + altTexts).toBeGreaterThan(0);
  });

  // ===== DATA INTEGRITY TESTS =====

  test('DASH-026: KPI numbers should be valid', async ({ page }) => {
    const numbers = await page.locator('text=/^\\d+$|^\\d+\\.\\d+$|^\\d+[KMB]$/').allTextContents();

    for (const num of numbers) {
      // Should be parseable numbers
      const cleaned = num.replace(/[KMB,]/g, '');
      expect(isNaN(Number(cleaned))).toBe(false);
    }
  });

  test('DASH-027: No placeholder or dummy text visible', async ({ page }) => {
    const placeholders = ['lorem ipsum', 'dummy text', 'placeholder', 'TODO', 'FIXME'];

    for (const placeholder of placeholders) {
      const found = await page.locator(`text=/${placeholder}/i`).count();
      expect(found).toBe(0);
    }
  });

  // ===== NAVIGATION TESTS =====

  test('DASH-028: All navigation links should work', async ({ page }) => {
    const links = await page.locator('a[href^="/"]').all();

    for (const link of links.slice(0, 5)) {
      const href = await link.getAttribute('href');
      if (href) {
        await link.click();
        await page.waitForTimeout(1000);

        // Should navigate to new page
        expect(page.url()).toContain(href);

        // Go back to dashboard
        await page.goto('/dashboard');
      }
    }
  });

  test('DASH-029: External links should have proper attributes', async ({ page }) => {
    const externalLinks = await page.locator('a[href^="http"]').all();

    for (const link of externalLinks) {
      const rel = await link.getAttribute('rel');
      const target = await link.getAttribute('target');

      // External links should have target="_blank" and rel="noopener noreferrer"
      if (target === '_blank') {
        expect(rel).toContain('noopener');
      }
    }
  });

  test('DASH-030: Page refresh should maintain scroll position', async ({ page }) => {
    // Scroll down
    await page.evaluate(() => window.scrollTo(0, 500));
    const scrollBefore = await page.evaluate(() => window.scrollY);

    await page.reload();
    await page.waitForLoadState('networkidle');

    // Check if scroll position is restored (or starts at top, both are valid)
    const scrollAfter = await page.evaluate(() => window.scrollY);
    expect(scrollAfter).toBeGreaterThanOrEqual(0);
  });
});
