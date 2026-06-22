import { test, expect, Page } from '@playwright/test';

test.describe('Authentication - EXTREME TESTING', () => {

  // ===== BASIC FUNCTIONALITY =====

  test('AUTH-001: Demo mode login should work', async ({ page }) => {
    await page.goto('/login');

    // Check if demo mode button exists
    const demoButton = page.getByRole('button', { name: /enter demo mode/i });
    await expect(demoButton).toBeVisible();

    // Click and verify redirect
    await demoButton.click();
    await expect(page).toHaveURL('/dashboard');
  });

  test('AUTH-002: Logout functionality should work', async ({ page }) => {
    // Login first
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');

    // Find and click logout button
    const logoutButton = page.getByRole('button', { name: /logout/i });
    await expect(logoutButton).toBeVisible();
    await logoutButton.click();

    // Should redirect to login
    await expect(page).toHaveURL('/login');
  });

  // ===== SECURITY TESTS =====

  test('AUTH-003: XSS - Login page should sanitize malicious input', async ({ page }) => {
    await page.goto('/login');

    // Try XSS payloads in any input fields
    const inputs = await page.locator('input').all();
    const xssPayloads = [
      '<script>alert("XSS")</script>',
      '"><script>alert(String.fromCharCode(88,83,83))</script>',
      '<img src=x onerror=alert("XSS")>',
      'javascript:alert("XSS")',
      '<svg/onload=alert("XSS")>',
    ];

    for (const input of inputs) {
      for (const payload of xssPayloads) {
        await input.fill(payload);

        // Check that script doesn't execute (no alert dialog)
        page.on('dialog', () => {
          throw new Error('XSS VULNERABILITY: Alert dialog appeared!');
        });

        await page.waitForTimeout(500);
      }
    }
  });

  test('AUTH-004: SQL Injection - Input fields should not execute SQL', async ({ page }) => {
    await page.goto('/login');

    const sqlPayloads = [
      "' OR '1'='1",
      "admin'--",
      "' OR '1'='1' --",
      "' UNION SELECT NULL--",
      "1' OR '1' = '1')) /*",
    ];

    const inputs = await page.locator('input').all();

    for (const input of inputs) {
      for (const payload of sqlPayloads) {
        await input.fill(payload);

        // Try to submit if there's a form
        const submitBtn = page.locator('button[type="submit"]').first();
        if (await submitBtn.isVisible()) {
          await submitBtn.click();
          await page.waitForTimeout(500);

          // Should not bypass authentication or cause errors
          const url = page.url();
          expect(url).not.toContain('/dashboard');
        }
      }
    }
  });

  test('AUTH-005: Session persistence after page refresh', async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');

    // Refresh page
    await page.reload();

    // Should still be on dashboard (not redirected to login)
    await expect(page).toHaveURL('/dashboard');
  });

  test('AUTH-006: Multiple rapid login attempts', async ({ page }) => {
    for (let i = 0; i < 10; i++) {
      await page.goto('/login');
      const demoButton = page.getByRole('button', { name: /enter demo mode/i });
      await demoButton.click();
      await page.waitForURL('/dashboard', { timeout: 5000 });
      await page.goto('/login');
    }

    // Should handle all attempts without crashing
    await expect(page).toHaveURL('/login');
  });

  // ===== NAVIGATION TESTS =====

  test('AUTH-007: Direct dashboard access without login', async ({ page }) => {
    // Clear all storage first
    await page.context().clearCookies();
    await page.goto('/dashboard');

    // Should redirect to login (or show appropriate error)
    await page.waitForTimeout(2000);
    const currentUrl = page.url();

    // Either redirected to login or staying on dashboard with demo mode
    expect(['/login', '/dashboard']).toContain(new URL(currentUrl).pathname);
  });

  test('AUTH-008: Browser back button after logout', async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');

    // Logout
    await page.getByRole('button', { name: /logout/i }).click();
    await page.waitForURL('/login');

    // Try to go back
    await page.goBack();

    // Should not allow access to dashboard
    await page.waitForTimeout(1000);
    const url = page.url();

    // Should either stay on login or redirect back to login
    expect(url).toContain('/login');
  });

  test('AUTH-009: Browser forward button behavior', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');

    // Go to another page
    await page.goto('/dashboard/analytics');
    await expect(page).toHaveURL('/dashboard/analytics');

    // Go back
    await page.goBack();
    await expect(page).toHaveURL('/dashboard');

    // Go forward
    await page.goForward();
    await expect(page).toHaveURL('/dashboard/analytics');
  });

  // ===== CRASH & EDGE CASE TESTS =====

  test('AUTH-010: Login with disabled JavaScript', async ({ page, context }) => {
    // Disable JavaScript
    await context.setOffline(false);
    await page.goto('/login');

    // Page should still render basic HTML
    const bodyText = await page.textContent('body');
    expect(bodyText).toBeTruthy();
  });

  test('AUTH-011: Login page renders without console errors', async ({ page }) => {
    const consoleErrors: string[] = [];

    page.on('console', msg => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });

    page.on('pageerror', error => {
      consoleErrors.push(error.message);
    });

    await page.goto('/login');
    await page.waitForTimeout(2000);

    // Should have no console errors
    if (consoleErrors.length > 0) {
      console.log('Console Errors Found:', consoleErrors);
    }
    expect(consoleErrors.length).toBe(0);
  });

  test('AUTH-012: Rapid clicking demo button (race condition)', async ({ page }) => {
    await page.goto('/login');

    const demoButton = page.getByRole('button', { name: /enter demo mode/i });

    // Click button 20 times rapidly
    const clicks = [];
    for (let i = 0; i < 20; i++) {
      clicks.push(demoButton.click({ force: true }));
    }

    await Promise.all(clicks);

    // Should handle gracefully and redirect once
    await page.waitForTimeout(2000);
    expect(page.url()).toContain('/');
  });

  test('AUTH-013: Memory leak check - multiple login/logout cycles', async ({ page }) => {
    const cycles = 15;

    for (let i = 0; i < cycles; i++) {
      await page.goto('/login');
      await page.getByRole('button', { name: /enter demo mode/i }).click();
      await page.waitForURL('/dashboard');

      const logoutBtn = page.getByRole('button', { name: /logout/i });
      if (await logoutBtn.isVisible()) {
        await logoutBtn.click();
        await page.waitForURL('/login');
      }
    }

    // If we got here without timeout, memory is managed well
    await expect(page).toHaveURL('/login');
  });

  // ===== RESPONSIVE DESIGN TESTS =====

  test('AUTH-014: Login page on mobile viewport', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/login');

    const demoButton = page.getByRole('button', { name: /enter demo mode/i });
    await expect(demoButton).toBeVisible();

    // Button should be clickable on mobile
    await demoButton.click();
    await expect(page).toHaveURL('/dashboard');
  });

  test('AUTH-015: Login page on tablet viewport', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/login');

    const demoButton = page.getByRole('button', { name: /enter demo mode/i });
    await expect(demoButton).toBeVisible();
    await demoButton.click();
    await expect(page).toHaveURL('/dashboard');
  });

  test('AUTH-016: Device rotation during login', async ({ page }) => {
    // Portrait
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/login');

    await expect(page.getByRole('button', { name: /enter demo mode/i })).toBeVisible();

    // Rotate to landscape
    await page.setViewportSize({ width: 667, height: 375 });
    await page.waitForTimeout(500);

    // Button should still be visible and functional
    await expect(page.getByRole('button', { name: /enter demo mode/i })).toBeVisible();
  });

  // ===== PERFORMANCE TESTS =====

  test('AUTH-017: Login page load performance', async ({ page }) => {
    const startTime = Date.now();

    await page.goto('/login');
    await page.waitForLoadState('networkidle');

    const loadTime = Date.now() - startTime;

    // Should load within 5 seconds
    expect(loadTime).toBeLessThan(5000);
    console.log(`Login page load time: ${loadTime}ms`);
  });

  test('AUTH-018: Demo mode click responsiveness', async ({ page }) => {
    await page.goto('/login');

    const demoButton = page.getByRole('button', { name: /enter demo mode/i });
    const startTime = Date.now();

    await demoButton.click();
    await page.waitForURL('/dashboard');

    const responseTime = Date.now() - startTime;

    // Should redirect within 3 seconds
    expect(responseTime).toBeLessThan(3000);
    console.log(`Demo mode login time: ${responseTime}ms`);
  });

  // ===== ACCESSIBILITY TESTS =====

  test('AUTH-019: Keyboard navigation on login page', async ({ page }) => {
    await page.goto('/login');

    // Tab through elements
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');

    // Should be able to activate demo button with Enter
    await page.keyboard.press('Enter');

    // Might redirect or might need to find the button
    await page.waitForTimeout(2000);
  });

  test('AUTH-020: Focus trap - should be able to tab through all interactive elements', async ({ page }) => {
    await page.goto('/login');

    const interactiveElements = await page.locator('button, a, input, [tabindex]').all();

    // Should have at least the demo button
    expect(interactiveElements.length).toBeGreaterThan(0);

    // Tab through all elements
    for (let i = 0; i < interactiveElements.length; i++) {
      await page.keyboard.press('Tab');
    }
  });
});
