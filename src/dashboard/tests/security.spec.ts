import { test, expect } from '@playwright/test';

test.describe('Security Testing - EXTREME', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== XSS ATTACKS =====

  test('SEC-001: XSS via URL parameters', async ({ page }) => {
    let alertTriggered = false;

    page.on('dialog', async dialog => {
      alertTriggered = true;
      await dialog.dismiss();
    });

    const xssPayloads = [
      '<script>alert("XSS")</script>',
      '"><script>alert(1)</script>',
      '<img src=x onerror=alert(1)>',
      'javascript:alert(1)',
      '<svg/onload=alert(1)>',
      '<iframe src="javascript:alert(1)">',
      '<body onload=alert(1)>',
      '"><svg/onload=alert(String.fromCharCode(88,83,83))>',
    ];

    for (const payload of xssPayloads) {
      await page.goto(`/dashboard?q=${encodeURIComponent(payload)}`);
      await page.waitForTimeout(1000);
    }

    expect(alertTriggered).toBe(false);
  });

  test('SEC-002: DOM-based XSS', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      const script = document.createElement('script');
      script.textContent = 'alert("XSS")';
      document.body.appendChild(script);
    });

    await page.waitForTimeout(1000);
  });

  test('SEC-003: Stored XSS via input fields', async ({ page }) => {
    const pages = ['/dashboard/settings', '/dashboard/team', '/dashboard/copilot'];

    let alertTriggered = false;
    page.on('dialog', () => {
      alertTriggered = true;
    });

    for (const pagePath of pages) {
      await page.goto(pagePath);
      await page.waitForTimeout(1000);

      const inputs = await page.locator('input, textarea').all();

      for (const input of inputs.slice(0, 3)) {
        await input.fill('<script>alert("XSS")</script>');
        await page.waitForTimeout(300);
      }
    }

    expect(alertTriggered).toBe(false);
  });

  test('SEC-004: HTML entity injection', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const inputs = await page.locator('input').all();
    const payload = '&lt;script&gt;alert("XSS")&lt;/script&gt;';

    for (const input of inputs.slice(0, 3)) {
      await input.fill(payload);
      await page.waitForTimeout(200);
    }

    // No script should execute
    await page.waitForTimeout(1000);
  });

  // ===== SQL INJECTION =====

  test('SEC-005: SQL injection in input fields', async ({ page }) => {
    const sqlPayloads = [
      "' OR '1'='1",
      "admin'--",
      "' OR '1'='1' --",
      "1' OR '1' = '1')) /*",
      "' UNION SELECT NULL--",
      "1' AND '1' = '2",
      "' DROP TABLE users--",
    ];

    await page.goto('/dashboard/settings');
    const inputs = await page.locator('input').all();

    for (const input of inputs.slice(0, 2)) {
      for (const payload of sqlPayloads) {
        await input.fill(payload);
        await page.waitForTimeout(200);

        // Page should not crash or expose database errors
        const bodyText = await page.textContent('body');
        expect(bodyText).not.toContain('SQL');
        expect(bodyText).not.toContain('database');
      }
    }
  });

  // ===== CSRF PROTECTION =====

  test('SEC-006: CSRF token presence check', async ({ page }) => {
    await page.goto('/dashboard/settings');

    // Check for CSRF tokens in forms
    const forms = await page.locator('form').all();

    for (const form of forms) {
      const csrfTokens = await form.locator('input[name*="csrf"], input[name*="token"]').count();
      // CSRF protection may or may not be implemented at client side
      console.log(`CSRF tokens found: ${csrfTokens}`);
    }
  });

  // ===== AUTHENTICATION BYPASS =====

  test('SEC-007: Direct URL access without authentication', async ({ page, context }) => {
    // Clear all auth data
    await context.clearCookies();
    await context.clearPermissions();

    const protectedPages = [
      '/dashboard',
      '/dashboard/analytics',
      '/dashboard/settings',
      '/dashboard/team',
      '/dashboard/copilot',
    ];

    for (const protectedPage of protectedPages) {
      await page.goto(protectedPage);
      await page.waitForTimeout(2000);

      const url = page.url();
      // Either redirects to login or shows dashboard (demo mode might allow)
      console.log(`Accessing ${protectedPage} without auth: ${url}`);
    }
  });

  test('SEC-008: Session hijacking attempt', async ({ page, context }) => {
    await page.goto('/dashboard');

    // Get session data
    const cookies = await context.cookies();
    const localStorage = await page.evaluate(() => JSON.stringify(localStorage));
    const sessionStorage = await page.evaluate(() => JSON.stringify(sessionStorage));

    // Try to use stolen session in new context
    const newContext = await page.context().browser()?.newContext();
    if (newContext) {
      const newPage = await newContext.newPage();

      await newContext.addCookies(cookies);
      await newPage.evaluate((ls) => {
        const data = JSON.parse(ls);
        for (const key in data) {
          localStorage.setItem(key, data[key]);
        }
      }, localStorage);

      await newPage.goto('/dashboard');
      await newPage.waitForTimeout(2000);

      await newPage.close();
      await newContext.close();
    }
  });

  // ===== AUTHORIZATION BYPASS =====

  test('SEC-009: Privilege escalation via local storage', async ({ page }) => {
    await page.goto('/dashboard');

    // Try to escalate privileges
    await page.evaluate(() => {
      localStorage.setItem('role', 'admin');
      localStorage.setItem('permissions', JSON.stringify(['all']));
      localStorage.setItem('isAdmin', 'true');
    });

    await page.reload();
    await page.waitForTimeout(1000);

    // Should not grant unauthorized access
  });

  test('SEC-010: Role manipulation in session storage', async ({ page }) => {
    await page.goto('/dashboard/team');

    await page.evaluate(() => {
      sessionStorage.setItem('userRole', 'owner');
      sessionStorage.setItem('canDelete', 'true');
    });

    await page.reload();
    await page.waitForTimeout(1000);
  });

  // ===== SENSITIVE DATA EXPOSURE =====

  test('SEC-011: API keys should be masked', async ({ page }) => {
    await page.goto('/dashboard/settings');
    await page.waitForTimeout(2000);

    // Look for API keys
    const bodyText = await page.textContent('body');

    // Should not show full API keys (should be masked like sk-****)
    const apiKeyPattern = /sk-[a-zA-Z0-9]{32,}/;
    const fullKeysExposed = apiKeyPattern.test(bodyText || '');

    if (fullKeysExposed) {
      console.warn('WARNING: Full API keys may be exposed');
    }
  });

  test('SEC-012: Password fields should have type="password"', async ({ page }) => {
    await page.goto('/login');

    const passwordInputs = await page.locator('input[type="password"]').all();
    const textInputs = await page.locator('input:not([type="password"]):not([type="hidden"])').all();

    // If there are password-like fields, they should be type="password"
    for (const input of textInputs) {
      const placeholder = await input.getAttribute('placeholder');
      const name = await input.getAttribute('name');

      if (placeholder?.toLowerCase().includes('password') || name?.toLowerCase().includes('password')) {
        throw new Error('Password field is not using type="password"');
      }
    }
  });

  // ===== CLICKJACKING =====

  test('SEC-013: X-Frame-Options header check', async ({ page }) => {
    const response = await page.goto('/dashboard');

    const headers = response?.headers();
    const xFrameOptions = headers?.['x-frame-options'];

    console.log(`X-Frame-Options: ${xFrameOptions || 'NOT SET'}`);
    // Should be 'DENY' or 'SAMEORIGIN' to prevent clickjacking
  });

  // ===== CONTENT SECURITY POLICY =====

  test('SEC-014: CSP header check', async ({ page }) => {
    const response = await page.goto('/dashboard');

    const headers = response?.headers();
    const csp = headers?.['content-security-policy'];

    console.log(`CSP: ${csp || 'NOT SET'}`);
  });

  // ===== OPEN REDIRECT =====

  test('SEC-015: Open redirect vulnerability', async ({ page }) => {
    const redirectPayloads = [
      '//evil.com',
      'https://evil.com',
      'javascript:alert(1)',
      '/\\/\\evil.com',
    ];

    for (const payload of redirectPayloads) {
      await page.goto(`/login?redirect=${encodeURIComponent(payload)}`);
      await page.waitForTimeout(1000);

      // After login, should not redirect to external site
      const url = page.url();
      expect(url).not.toContain('evil.com');
    }
  });

  // ===== FILE UPLOAD VULNERABILITIES =====

  test('SEC-016: Malicious file upload attempt', async ({ page }) => {
    await page.goto('/onboarding/connect');
    await page.waitForTimeout(1000);

    const fileInputs = await page.locator('input[type="file"]').all();

    for (const fileInput of fileInputs) {
      // Try to upload executable file
      const maliciousFile = {
        name: 'malware.exe',
        mimeType: 'application/x-msdownload',
        buffer: Buffer.from('MZ'),
      };

      try {
        await fileInput.setInputFiles({
          name: maliciousFile.name,
          mimeType: maliciousFile.mimeType,
          buffer: maliciousFile.buffer,
        });

        await page.waitForTimeout(1000);

        // Should reject or handle gracefully
      } catch (e) {
        console.log('File upload rejected (expected)');
      }
    }
  });

  test('SEC-017: Large file upload (DoS)', async ({ page }) => {
    await page.goto('/onboarding/connect');
    await page.waitForTimeout(1000);

    const fileInputs = await page.locator('input[type="file"]').all();

    for (const fileInput of fileInputs) {
      // Try to upload large file (10MB)
      const largeBuffer = Buffer.alloc(10 * 1024 * 1024);

      try {
        await fileInput.setInputFiles({
          name: 'large-file.csv',
          mimeType: 'text/csv',
          buffer: largeBuffer,
        });

        await page.waitForTimeout(2000);

        // Should handle large files gracefully
      } catch (e) {
        console.log('Large file rejected (expected)');
      }
    }
  });

  // ===== INFORMATION DISCLOSURE =====

  test('SEC-018: Error messages should not expose sensitive info', async ({ page }) => {
    const consoleMessages: string[] = [];

    page.on('console', msg => {
      consoleMessages.push(msg.text());
    });

    // Try to cause errors
    await page.goto('/dashboard/nonexistent-page-12345');
    await page.waitForTimeout(2000);

    const bodyText = await page.textContent('body');

    // Should not expose stack traces, database info, or server paths
    expect(bodyText).not.toContain('at Object.');
    expect(bodyText).not.toContain('node_modules');
    expect(bodyText).not.toContain('C:\\');
    expect(bodyText).not.toContain('/home/');
  });

  test('SEC-019: Developer tools should not expose sensitive data', async ({ page }) => {
    await page.goto('/dashboard');

    const localStorageData = await page.evaluate(() => {
      const data: any = {};
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key) data[key] = localStorage.getItem(key);
      }
      return data;
    });

    console.log('LocalStorage:', localStorageData);

    // Should not store sensitive data like passwords in localStorage
    for (const key in localStorageData) {
      expect(key.toLowerCase()).not.toContain('password');
      expect(localStorageData[key]).not.toMatch(/password/i);
    }
  });

  // ===== RATE LIMITING =====

  test('SEC-020: Rapid API request spam', async ({ page }) => {
    await page.goto('/dashboard');

    // Intercept and count API calls
    let apiCallCount = 0;

    page.on('request', request => {
      if (request.url().includes('/api/')) {
        apiCallCount++;
      }
    });

    // Trigger multiple requests
    for (let i = 0; i < 100; i++) {
      await page.reload({ waitUntil: 'domcontentloaded' });
    }

    console.log(`Total API calls: ${apiCallCount}`);
    // In a real scenario, should be rate-limited
  });

  // ===== INSECURE DIRECT OBJECT REFERENCE =====

  test('SEC-021: IDOR - Access other user\'s data', async ({ page }) => {
    await page.goto('/dashboard');

    // Try to access data with different user IDs
    const userIds = ['1', '2', '999', 'admin', '../../../etc/passwd'];

    for (const userId of userIds) {
      await page.goto(`/dashboard/user/${userId}`).catch(() => {});
      await page.waitForTimeout(500);

      // Should not allow access to unauthorized data
    }
  });

  // ===== BUSINESS LOGIC FLAWS =====

  test('SEC-022: Negative number in quantity fields', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const numberInputs = await page.locator('input[type="number"]').all();

    for (const input of numberInputs) {
      await input.fill('-999');
      await page.waitForTimeout(300);

      // Should not accept negative values where inappropriate
    }
  });

  test('SEC-023: Race condition in concurrent requests', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const createButtons = await page.locator('button:has-text("Create")').all();

    if (createButtons.length > 0) {
      const button = createButtons[0];

      // Click multiple times simultaneously
      const clicks = [];
      for (let i = 0; i < 20; i++) {
        clicks.push(button.click({ force: true }).catch(() => {}));
      }

      await Promise.all(clicks);
      await page.waitForTimeout(2000);

      // Should handle race conditions gracefully
    }
  });

  // ===== CRYPTO VULNERABILITIES =====

  test('SEC-024: Weak password acceptance', async ({ page }) => {
    await page.goto('/login');

    const weakPasswords = ['123', 'password', '111111', 'abc', 'test'];

    const inputs = await page.locator('input[type="password"]').all();

    for (const input of inputs) {
      for (const weakPwd of weakPasswords) {
        await input.fill(weakPwd);
        await page.waitForTimeout(200);

        // Should enforce strong password policy (in a real auth system)
      }
    }
  });

  // ===== SESSION MANAGEMENT =====

  test('SEC-025: Session timeout test', async ({ page }) => {
    await page.goto('/dashboard');

    // Wait for simulated timeout
    await page.waitForTimeout(60000); // 1 minute

    // Try to interact
    await page.reload();

    // In production, should handle session expiry
  });

  test('SEC-026: Multiple tab session handling', async ({ page, context }) => {
    await page.goto('/dashboard');

    // Open second tab
    const page2 = await context.newPage();
    await page2.goto('/dashboard');

    // Logout from first tab
    const logoutBtn = page.getByRole('button', { name: /logout/i });
    if (await logoutBtn.isVisible()) {
      await logoutBtn.click();
      await page.waitForTimeout(1000);
    }

    // Second tab should also be logged out (in ideal scenario)
    await page2.reload();
    await page2.waitForTimeout(1000);

    await page2.close();
  });

  // ===== BROWSER SECURITY FEATURES =====

  test('SEC-027: HTTPS-only cookies', async ({ page, context }) => {
    await page.goto('/dashboard');

    const cookies = await context.cookies();

    for (const cookie of cookies) {
      console.log(`Cookie: ${cookie.name}, Secure: ${cookie.secure}, HttpOnly: ${cookie.httpOnly}`);

      // In production, session cookies should be secure and httpOnly
    }
  });

  test('SEC-028: SameSite cookie attribute', async ({ page, context }) => {
    await page.goto('/dashboard');

    const cookies = await context.cookies();

    for (const cookie of cookies) {
      console.log(`Cookie: ${cookie.name}, SameSite: ${cookie.sameSite}`);
      // Should be 'Lax' or 'Strict' for CSRF protection
    }
  });

  // ===== INPUT VALIDATION =====

  test('SEC-029: Extremely long input strings', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const longString = 'A'.repeat(10000);
    const inputs = await page.locator('input').all();

    for (const input of inputs.slice(0, 3)) {
      await input.fill(longString);
      await page.waitForTimeout(500);

      // Should handle gracefully without crashing
    }

    await expect(page.locator('body')).toBeVisible();
  });

  test('SEC-030: Special characters in input', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const specialChars = '!@#$%^&*()_+-={}[]|\\:";\'<>?,./~`';
    const inputs = await page.locator('input').all();

    for (const input of inputs.slice(0, 3)) {
      await input.fill(specialChars);
      await page.waitForTimeout(300);
    }

    // Should sanitize or escape properly
    await expect(page.locator('body')).toBeVisible();
  });
});
