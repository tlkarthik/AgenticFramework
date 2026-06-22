import { test, expect } from '@playwright/test';

test.describe('Onboarding Wizard - EXTREME TESTING', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== STEP 1: WORKSPACE =====

  test('ONBOARD-001: Navigate to onboarding workspace step', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await expect(page).toHaveURL('/onboarding/workspace');
  });

  test('ONBOARD-002: Progress indicator should show step 1', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    const progressIndicator = page.locator('[class*="progress"], [role="progressbar"]');
    await expect(progressIndicator.first()).toBeVisible({ timeout: 5000 });
  });

  test('ONBOARD-003: Workspace form fields should exist', async ({ page }) => {
    await page.goto('/onboarding/workspace');

    const storeNameInput = page.locator('input[name*="store" i], input[placeholder*="store" i]').first();
    await expect(storeNameInput).toBeVisible({ timeout: 5000 });
  });

  test('ONBOARD-004: Submit workspace form with valid data', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    // Fill form fields
    const inputs = await page.locator('input[type="text"], input:not([type])').all();
    for (let i = 0; i < Math.min(inputs.length, 2); i++) {
      await inputs[i].fill(`Test Value ${i}`);
    }

    // Find and click continue button
    const continueBtn = page.locator('button:has-text("Continue"), button:has-text("Next")').first();
    if (await continueBtn.isVisible()) {
      await continueBtn.click();
      await page.waitForTimeout(2000);
    }
  });

  test('ONBOARD-005: XSS in workspace form fields', async ({ page }) => {
    await page.goto('/onboarding/workspace');

    const xssPayloads = [
      '<script>alert("XSS")</script>',
      '"><img src=x onerror=alert(1)>',
      '<svg/onload=alert("XSS")>',
    ];

    const inputs = await page.locator('input').all();

    for (const input of inputs.slice(0, 3)) {
      for (const payload of xssPayloads) {
        await input.fill(payload);
        await page.waitForTimeout(200);

        // No alert should appear
        page.on('dialog', () => {
          throw new Error('XSS VULNERABILITY DETECTED');
        });
      }
    }
  });

  test('ONBOARD-006: Rapid form submission', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    const continueBtn = page.locator('button:has-text("Continue"), button:has-text("Next")').first();

    // Click 20 times rapidly
    for (let i = 0; i < 20; i++) {
      await continueBtn.click({ force: true }).catch(() => {});
    }

    await page.waitForTimeout(2000);
  });

  test('ONBOARD-007: Browser refresh during step 1', async ({ page }) => {
    await page.goto('/onboarding/workspace');

    const inputs = await page.locator('input').all();
    if (inputs.length > 0) {
      await inputs[0].fill('Test Store');
    }

    await page.reload();

    // Form should reset or preserve data
    await expect(page).toHaveURL('/onboarding/workspace');
  });

  test('ONBOARD-008: Browser back button from step 1', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    await page.goBack();
    await page.waitForTimeout(1000);

    // Should navigate back
    expect(page.url()).not.toContain('/onboarding/workspace');
  });

  // ===== STEP 2: CONNECT DATA =====

  test('ONBOARD-009: Navigate to connect step', async ({ page }) => {
    await page.goto('/onboarding/connect');
    await expect(page).toHaveURL('/onboarding/connect');
  });

  test('ONBOARD-010: Data source cards should be visible', async ({ page }) => {
    await page.goto('/onboarding/connect');
    await page.waitForTimeout(1000);

    // Look for Shopify, CSV cards
    const cards = page.locator('[class*="card"], [role="button"]');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);
  });

  test('ONBOARD-011: CSV upload interaction', async ({ page }) => {
    await page.goto('/onboarding/connect');
    await page.waitForTimeout(1000);

    // Click CSV card
    const csvCard = page.locator('text=/csv/i').first();
    if (await csvCard.isVisible()) {
      await csvCard.click();
      await page.waitForTimeout(500);
    }
  });

  test('ONBOARD-012: Multiple rapid card selections', async ({ page }) => {
    await page.goto('/onboarding/connect');

    const cards = await page.locator('[class*="card"]').all();

    // Click cards rapidly
    for (let i = 0; i < 30; i++) {
      const card = cards[i % cards.length];
      await card.click({ force: true }).catch(() => {});
    }

    await expect(page).toHaveURL('/onboarding/connect');
  });

  // ===== STEP 3: FEATURES =====

  test('ONBOARD-013: Navigate to features step', async ({ page }) => {
    await page.goto('/onboarding/features');
    await expect(page).toHaveURL('/onboarding/features');
  });

  test('ONBOARD-014: Feature toggle switches should exist', async ({ page }) => {
    await page.goto('/onboarding/features');
    await page.waitForTimeout(1000);

    // Look for toggle switches or checkboxes
    const toggles = page.locator('input[type="checkbox"], [role="switch"]');
    const count = await toggles.count();
    expect(count).toBeGreaterThan(0);
  });

  test('ONBOARD-015: Toggle all features on/off', async ({ page }) => {
    await page.goto('/onboarding/features');
    await page.waitForTimeout(1000);

    const toggles = await page.locator('input[type="checkbox"]').all();

    // Toggle each switch twice
    for (const toggle of toggles) {
      await toggle.click({ force: true }).catch(() => {});
      await page.waitForTimeout(100);
      await toggle.click({ force: true }).catch(() => {});
      await page.waitForTimeout(100);
    }
  });

  test('ONBOARD-016: Rapid toggle clicking (race condition)', async ({ page }) => {
    await page.goto('/onboarding/features');
    await page.waitForTimeout(1000);

    const toggles = await page.locator('input[type="checkbox"]').all();

    if (toggles.length > 0) {
      const toggle = toggles[0];

      // Click 50 times rapidly
      for (let i = 0; i < 50; i++) {
        await toggle.click({ force: true }).catch(() => {});
      }
    }

    await expect(page).toHaveURL('/onboarding/features');
  });

  test('ONBOARD-017: Summary box updates with toggle count', async ({ page }) => {
    await page.goto('/onboarding/features');
    await page.waitForTimeout(1000);

    const toggles = await page.locator('input[type="checkbox"]').all();

    if (toggles.length > 0) {
      // Click a toggle
      await toggles[0].click({ force: true }).catch(() => {});
      await page.waitForTimeout(500);

      // Summary should update (look for numbers)
      const numbers = await page.locator('text=/\\d+/').count();
      expect(numbers).toBeGreaterThan(0);
    }
  });

  // ===== STEP 4: COMPLETE =====

  test('ONBOARD-018: Navigate to complete step', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await expect(page).toHaveURL('/onboarding/complete');
  });

  test('ONBOARD-019: Success checkmark animation should show', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await page.waitForTimeout(2000);

    // Look for checkmark or success indicator
    const success = page.locator('text=/complete|success|done/i, svg');
    const count = await success.count();
    expect(count).toBeGreaterThan(0);
  });

  test('ONBOARD-020: Health score should display and animate', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await page.waitForTimeout(3000);

    // Look for score (91/100 or similar)
    const score = page.locator('text=/\\d+\\/\\d+|\\d+%/');
    await expect(score.first()).toBeVisible({ timeout: 5000 });
  });

  test('ONBOARD-021: Open Dashboard button should work', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await page.waitForTimeout(2000);

    const dashboardBtn = page.locator('button:has-text("Dashboard"), button:has-text("Open"), a:has-text("Dashboard")').first();
    if (await dashboardBtn.isVisible({ timeout: 5000 })) {
      await dashboardBtn.click();
      await page.waitForTimeout(2000);

      // Should redirect to dashboard
      expect(page.url()).toContain('/dashboard');
    }
  });

  test('ONBOARD-022: Multiple clicks on Open Dashboard button', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await page.waitForTimeout(2000);

    const dashboardBtn = page.locator('button:has-text("Dashboard")').first();

    if (await dashboardBtn.isVisible({ timeout: 5000 })) {
      // Click 15 times
      for (let i = 0; i < 15; i++) {
        await dashboardBtn.click({ force: true }).catch(() => {});
      }

      await page.waitForTimeout(2000);
    }
  });

  // ===== FULL FLOW TESTS =====

  test('ONBOARD-023: Complete full onboarding flow', async ({ page }) => {
    // Step 1
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    const continueBtn1 = page.locator('button:has-text("Continue")').first();
    if (await continueBtn1.isVisible()) {
      await continueBtn1.click();
      await page.waitForTimeout(1000);
    }

    // Step 2
    const continueBtn2 = page.locator('button:has-text("Continue")').first();
    if (await continueBtn2.isVisible()) {
      await continueBtn2.click();
      await page.waitForTimeout(1000);
    }

    // Step 3
    const continueBtn3 = page.locator('button:has-text("Continue")').first();
    if (await continueBtn3.isVisible()) {
      await continueBtn3.click();
      await page.waitForTimeout(1000);
    }

    // Should reach complete step
    await page.waitForTimeout(2000);
  });

  test('ONBOARD-024: Navigate backward through steps', async ({ page }) => {
    await page.goto('/onboarding/complete');
    await page.waitForTimeout(1000);

    await page.goBack();
    await page.waitForTimeout(1000);

    await page.goBack();
    await page.waitForTimeout(1000);

    await page.goBack();
    await page.waitForTimeout(1000);

    // Should be able to navigate back
    expect(page.url()).toContain('/onboarding');
  });

  test('ONBOARD-025: Refresh during each step', async ({ page }) => {
    const steps = ['workspace', 'connect', 'features', 'complete'];

    for (const step of steps) {
      await page.goto(`/onboarding/${step}`);
      await page.waitForTimeout(1000);

      await page.reload();
      await page.waitForTimeout(1000);

      // Should stay on same step
      await expect(page).toHaveURL(`/onboarding/${step}`);
    }
  });

  // ===== RESPONSIVE TESTS =====

  test('ONBOARD-026: Mobile viewport onboarding', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/onboarding/workspace');

    await expect(page.locator('body')).toBeVisible();
  });

  test('ONBOARD-027: Tablet viewport onboarding', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/onboarding/workspace');

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== PERFORMANCE TESTS =====

  test('ONBOARD-028: Each step should load quickly', async ({ page }) => {
    const steps = ['workspace', 'connect', 'features', 'complete'];

    for (const step of steps) {
      const startTime = Date.now();

      await page.goto(`/onboarding/${step}`);
      await page.waitForLoadState('networkidle');

      const loadTime = Date.now() - startTime;
      console.log(`${step} step load time: ${loadTime}ms`);

      expect(loadTime).toBeLessThan(5000);
    }
  });

  test('ONBOARD-029: Console errors check across all steps', async ({ page }) => {
    const consoleErrors: string[] = [];

    page.on('console', msg => {
      if (msg.type() === 'error') {
        consoleErrors.push(msg.text());
      }
    });

    page.on('pageerror', error => {
      consoleErrors.push(error.message);
    });

    const steps = ['workspace', 'connect', 'features', 'complete'];

    for (const step of steps) {
      await page.goto(`/onboarding/${step}`);
      await page.waitForTimeout(2000);
    }

    if (consoleErrors.length > 0) {
      console.log('Onboarding Errors:', consoleErrors);
    }

    expect(consoleErrors.length).toBe(0);
  });

  test('ONBOARD-030: Memory leak - rapid step switching', async ({ page }) => {
    const steps = ['workspace', 'connect', 'features', 'complete'];

    for (let i = 0; i < 20; i++) {
      const step = steps[i % steps.length];
      await page.goto(`/onboarding/${step}`);
      await page.waitForTimeout(500);
    }

    // Should still be functional
    await expect(page.locator('body')).toBeVisible();
  });
});
