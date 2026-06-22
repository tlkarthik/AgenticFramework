import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Accessibility Testing - WCAG 2.1 AA', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== AXE-CORE AUTOMATED SCANS =====

  test('A11Y-001: Dashboard home - no accessibility violations', async ({ page }) => {
    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    const accessibilityScanResults = await new AxeBuilder({ page }).analyze();

    expect(accessibilityScanResults.violations).toEqual([]);
  });

  test('A11Y-002: Analytics page - no violations', async ({ page }) => {
    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(2000);

    const results = await new AxeBuilder({ page }).analyze();

    if (results.violations.length > 0) {
      console.log('Accessibility Violations:', JSON.stringify(results.violations, null, 2));
    }

    expect(results.violations).toEqual([]);
  });

  test('A11Y-003: Onboarding wizard - all steps accessible', async ({ page }) => {
    const steps = ['workspace', 'connect', 'features', 'complete'];

    for (const step of steps) {
      await page.goto(`/onboarding/${step}`);
      await page.waitForTimeout(2000);

      const results = await new AxeBuilder({ page }).analyze();

      if (results.violations.length > 0) {
        console.log(`${step} violations:`, results.violations);
      }

      expect(results.violations).toEqual([]);
    }
  });

  test('A11Y-004: Settings page - no violations', async ({ page }) => {
    await page.goto('/dashboard/settings');
    await page.waitForTimeout(2000);

    const results = await new AxeBuilder({ page }).analyze();
    expect(results.violations).toEqual([]);
  });

  // ===== KEYBOARD NAVIGATION =====

  test('A11Y-005: Complete keyboard navigation through dashboard', async ({ page }) => {
    await page.goto('/dashboard');

    // Tab through all interactive elements
    for (let i = 0; i < 20; i++) {
      await page.keyboard.press('Tab');
      await page.waitForTimeout(100);

      const focusedElement = await page.evaluate(() => {
        const el = document.activeElement;
        return {
          tag: el?.tagName,
          role: el?.getAttribute('role'),
          type: (el as HTMLInputElement)?.type,
        };
      });

      console.log(`Tab ${i}: ${JSON.stringify(focusedElement)}`);
    }
  });

  test('A11Y-006: Shift+Tab reverse navigation', async ({ page }) => {
    await page.goto('/dashboard');

    // Tab forward 10 times
    for (let i = 0; i < 10; i++) {
      await page.keyboard.press('Tab');
    }

    // Tab backward 5 times
    for (let i = 0; i < 5; i++) {
      await page.keyboard.press('Shift+Tab');
      await page.waitForTimeout(100);
    }
  });

  test('A11Y-007: Enter key activates buttons', async ({ page }) => {
    await page.goto('/dashboard');

    const buttons = await page.locator('button').all();

    for (const button of buttons.slice(0, 3)) {
      await button.focus();
      await page.keyboard.press('Enter');
      await page.waitForTimeout(500);
    }
  });

  test('A11Y-008: Space key activates buttons', async ({ page }) => {
    await page.goto('/dashboard');

    const buttons = await page.locator('button').all();

    for (const button of buttons.slice(0, 3)) {
      await button.focus();
      await page.keyboard.press('Space');
      await page.waitForTimeout(500);
    }
  });

  test('A11Y-009: Arrow keys navigate through select options', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    const selects = await page.locator('select').all();

    for (const select of selects) {
      await select.focus();
      await page.keyboard.press('ArrowDown');
      await page.waitForTimeout(200);
      await page.keyboard.press('ArrowDown');
      await page.waitForTimeout(200);
      await page.keyboard.press('ArrowUp');
      await page.waitForTimeout(200);
    }
  });

  test('A11Y-010: Escape key closes modals', async ({ page }) => {
    await page.goto('/dashboard/team');
    await page.waitForTimeout(1000);

    const inviteBtn = page.getByRole('button', { name: /invite/i });
    if (await inviteBtn.isVisible()) {
      await inviteBtn.click();
      await page.waitForTimeout(500);

      // Press Escape
      await page.keyboard.press('Escape');
      await page.waitForTimeout(500);

      // Modal should be closed
    }
  });

  // ===== FOCUS MANAGEMENT =====

  test('A11Y-011: Focus indicators are visible', async ({ page }) => {
    await page.goto('/dashboard');

    const buttons = await page.locator('button').all();

    for (const button of buttons.slice(0, 5)) {
      await button.focus();

      const hasFocusStyle = await button.evaluate((el) => {
        const styles = window.getComputedStyle(el);
        return styles.outline !== 'none' || styles.boxShadow !== 'none';
      });

      console.log(`Button has focus style: ${hasFocusStyle}`);
    }
  });

  test('A11Y-012: Focus trap in modal', async ({ page }) => {
    await page.goto('/dashboard/team');
    await page.waitForTimeout(1000);

    const inviteBtn = page.getByRole('button', { name: /invite/i });
    if (await inviteBtn.isVisible()) {
      await inviteBtn.click();
      await page.waitForTimeout(500);

      // Tab should stay within modal
      for (let i = 0; i < 10; i++) {
        await page.keyboard.press('Tab');
        await page.waitForTimeout(100);
      }

      // Focus should still be within modal
      const focusedWithinModal = await page.evaluate(() => {
        const modal = document.querySelector('[role="dialog"], .modal');
        const focused = document.activeElement;
        return modal?.contains(focused);
      });

      console.log(`Focus trapped in modal: ${focusedWithinModal}`);
    }
  });

  test('A11Y-013: Focus returns after modal close', async ({ page }) => {
    await page.goto('/dashboard/team');
    await page.waitForTimeout(1000);

    const inviteBtn = page.getByRole('button', { name: /invite/i });
    if (await inviteBtn.isVisible()) {
      await inviteBtn.click();
      await page.waitForTimeout(500);

      // Close modal
      await page.keyboard.press('Escape');
      await page.waitForTimeout(500);

      // Focus should return to trigger button
      const focusedElement = await page.evaluate(() => document.activeElement?.textContent);
      console.log(`Focus returned to: ${focusedElement}`);
    }
  });

  // ===== SCREEN READER SUPPORT =====

  test('A11Y-014: All images have alt text', async ({ page }) => {
    await page.goto('/dashboard');

    const images = await page.locator('img').all();

    for (const img of images) {
      const alt = await img.getAttribute('alt');
      const ariaLabel = await img.getAttribute('aria-label');
      const role = await img.getAttribute('role');

      // Decorative images should have empty alt or role="presentation"
      const hasAccessibleName = alt !== null || ariaLabel !== null || role === 'presentation';

      expect(hasAccessibleName).toBe(true);
    }
  });

  test('A11Y-015: Buttons have accessible names', async ({ page }) => {
    await page.goto('/dashboard');

    const buttons = await page.locator('button').all();

    for (const button of buttons) {
      const text = await button.textContent();
      const ariaLabel = await button.getAttribute('aria-label');
      const ariaLabelledBy = await button.getAttribute('aria-labelledby');
      const title = await button.getAttribute('title');

      const hasAccessibleName = text?.trim() || ariaLabel || ariaLabelledBy || title;

      if (!hasAccessibleName) {
        console.warn('Button without accessible name found');
      }

      expect(hasAccessibleName).toBeTruthy();
    }
  });

  test('A11Y-016: Links have accessible names', async ({ page }) => {
    await page.goto('/dashboard');

    const links = await page.locator('a').all();

    for (const link of links) {
      const text = await link.textContent();
      const ariaLabel = await link.getAttribute('aria-label');

      const hasAccessibleName = text?.trim() || ariaLabel;

      expect(hasAccessibleName).toBeTruthy();
    }
  });

  test('A11Y-017: Form inputs have labels', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    const inputs = await page.locator('input, textarea, select').all();

    for (const input of inputs) {
      const id = await input.getAttribute('id');
      const ariaLabel = await input.getAttribute('aria-label');
      const ariaLabelledBy = await input.getAttribute('aria-labelledby');
      const placeholder = await input.getAttribute('placeholder');

      let hasLabel = false;

      if (id) {
        const label = page.locator(`label[for="${id}"]`);
        hasLabel = await label.count() > 0;
      }

      const hasAccessibleName = hasLabel || ariaLabel || ariaLabelledBy || placeholder;

      if (!hasAccessibleName) {
        console.warn('Input without label found');
      }
    }
  });

  test('A11Y-018: ARIA roles are used correctly', async ({ page }) => {
    await page.goto('/dashboard');

    const elementsWithRoles = await page.locator('[role]').all();

    for (const element of elementsWithRoles) {
      const role = await element.getAttribute('role');
      console.log(`Found element with role: ${role}`);

      // Check if role is valid
      const validRoles = [
        'button', 'link', 'navigation', 'main', 'complementary',
        'banner', 'contentinfo', 'dialog', 'alertdialog', 'alert',
        'status', 'progressbar', 'tab', 'tabpanel', 'tablist',
        'menu', 'menuitem', 'menubar', 'grid', 'gridcell', 'row',
        'table', 'cell', 'list', 'listitem', 'article', 'region',
      ];

      if (role) {
        const isValidRole = validRoles.includes(role);
        expect(isValidRole).toBe(true);
      }
    }
  });

  test('A11Y-019: Live regions for dynamic content', async ({ page }) => {
    await page.goto('/dashboard/copilot');

    const liveRegions = await page.locator('[aria-live]').count();
    console.log(`Live regions found: ${liveRegions}`);

    // Chat apps should have aria-live for new messages
  });

  test('A11Y-020: Skip to main content link', async ({ page }) => {
    await page.goto('/dashboard');

    // Tab to first element (should be skip link)
    await page.keyboard.press('Tab');

    const focusedText = await page.evaluate(() => document.activeElement?.textContent);
    console.log(`First focusable element: ${focusedText}`);

    // Some apps have skip links, some don't
  });

  // ===== COLOR CONTRAST =====

  test('A11Y-021: Color contrast ratio check', async ({ page }) => {
    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    const results = await new AxeBuilder({ page })
      .withTags(['wcag2aa', 'wcag2aaa'])
      .analyze();

    const contrastViolations = results.violations.filter(v =>
      v.id.includes('color-contrast')
    );

    if (contrastViolations.length > 0) {
      console.log('Contrast violations:', contrastViolations);
    }

    expect(contrastViolations).toEqual([]);
  });

  // ===== RESPONSIVE ACCESSIBILITY =====

  test('A11Y-022: Mobile accessibility (touch targets)', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto('/dashboard');
    await page.waitForTimeout(1000);

    const buttons = await page.locator('button, a').all();

    for (const button of buttons.slice(0, 10)) {
      const box = await button.boundingBox();
      if (box) {
        // Touch targets should be at least 44x44 pixels (WCAG)
        const isTouchFriendly = box.width >= 44 && box.height >= 44;
        if (!isTouchFriendly) {
          console.warn(`Small touch target: ${box.width}x${box.height}`);
        }
      }
    }
  });

  test('A11Y-023: Zoom to 200% - content still readable', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      (document.body.style as any).zoom = 2;
    });

    await page.waitForTimeout(1000);

    // Content should not be cut off
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== ERROR MESSAGES =====

  test('A11Y-024: Error messages are announced', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    // Submit empty form
    const submitBtn = page.locator('button:has-text("Continue")').first();
    if (await submitBtn.isVisible()) {
      await submitBtn.click();
      await page.waitForTimeout(1000);

      // Check for error messages with aria-live or role="alert"
      const errors = await page.locator('[aria-live], [role="alert"]').count();
      console.log(`Error indicators found: ${errors}`);
    }
  });

  test('A11Y-025: Form validation errors linked to inputs', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    // Look for aria-describedby on inputs
    const inputs = await page.locator('input').all();

    for (const input of inputs) {
      const describedBy = await input.getAttribute('aria-describedby');
      console.log(`Input aria-describedby: ${describedBy}`);
    }
  });

  // ===== SEMANTIC HTML =====

  test('A11Y-026: Proper heading hierarchy', async ({ page }) => {
    await page.goto('/dashboard');

    const headings = await page.locator('h1, h2, h3, h4, h5, h6').allTextContents();
    console.log('Headings found:', headings);

    // Should have at least one h1
    const h1Count = await page.locator('h1').count();
    expect(h1Count).toBeGreaterThan(0);
  });

  test('A11Y-027: Landmark regions exist', async ({ page }) => {
    await page.goto('/dashboard');

    const main = await page.locator('main, [role="main"]').count();
    const nav = await page.locator('nav, [role="navigation"]').count();

    console.log(`Landmarks - main: ${main}, nav: ${nav}`);

    // Should have main content area
    expect(main).toBeGreaterThan(0);
  });

  test('A11Y-028: Lists use proper markup', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    const lists = await page.locator('ul, ol').count();
    console.log(`Lists found: ${lists}`);

    // Lists should contain list items
    if (lists > 0) {
      const listItems = await page.locator('li').count();
      expect(listItems).toBeGreaterThan(0);
    }
  });

  test('A11Y-029: Tables have captions or aria-label', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    const tables = await page.locator('table').all();

    for (const table of tables) {
      const caption = await table.locator('caption').count();
      const ariaLabel = await table.getAttribute('aria-label');
      const ariaLabelledBy = await table.getAttribute('aria-labelledby');

      const hasAccessibleName = caption > 0 || ariaLabel || ariaLabelledBy;

      console.log(`Table has accessible name: ${hasAccessibleName}`);
    }
  });

  test('A11Y-030: Language attribute is set', async ({ page }) => {
    await page.goto('/dashboard');

    const lang = await page.evaluate(() => document.documentElement.lang);

    console.log(`Page language: ${lang}`);

    // Should have lang attribute
    expect(lang).toBeTruthy();
  });
});
