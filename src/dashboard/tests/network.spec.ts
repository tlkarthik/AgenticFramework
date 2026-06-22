import { test, expect } from '@playwright/test';

test.describe('Network Failure Tests - EXTREME', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== OFFLINE MODE =====

  test('NET-001: Complete offline mode', async ({ page, context }) => {
    await page.goto('/dashboard');

    // Go offline
    await context.setOffline(true);

    await page.reload().catch(() => {});
    await page.waitForTimeout(2000);

    // Should show offline message or cached content
    const bodyText = await page.textContent('body').catch(() => '');
    expect(bodyText).toBeTruthy();
  });

  test('NET-002: Go offline mid-page load', async ({ page, context }) => {
    const navigation = page.goto('/dashboard/analytics');

    // Go offline during navigation
    await page.waitForTimeout(200);
    await context.setOffline(true);

    try {
      await navigation;
    } catch (e) {
      console.log('Navigation failed as expected');
    }

    await page.waitForTimeout(2000);
  });

  test('NET-003: Intermittent connectivity', async ({ page, context }) => {
    for (let i = 0; i < 10; i++) {
      // Toggle offline/online
      await context.setOffline(i % 2 === 0);
      await page.reload().catch(() => {});
      await page.waitForTimeout(1000);
    }

    // Back online
    await context.setOffline(false);
    await page.goto('/dashboard');
    await expect(page).toHaveURL('/dashboard');
  });

  // ===== SLOW NETWORK (3G) =====

  test('NET-004: Slow 3G simulation', async ({ page }) => {
    // Simulate slow 3G (delay all requests by 2 seconds)
    await page.route('**/*', async route => {
      await new Promise(resolve => setTimeout(resolve, 2000));
      await route.continue();
    });

    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(5000);

    // Should eventually load
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-005: Very slow network (10s delay)', async ({ page }) => {
    await page.route('**/*', async route => {
      await new Promise(resolve => setTimeout(resolve, 10000));
      await route.continue();
    });

    const startTime = Date.now();
    await page.goto('/dashboard').catch(() => {});
    const loadTime = Date.now() - startTime;

    console.log(`Load time with 10s delay: ${loadTime}ms`);
  });

  test('NET-006: Random network delays', async ({ page }) => {
    await page.route('**/*', async route => {
      const delay = Math.random() * 5000; // 0-5 seconds random delay
      await new Promise(resolve => setTimeout(resolve, delay));
      await route.continue();
    });

    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(8000);

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== API FAILURES =====

  test('NET-007: All API requests fail (404)', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 404,
      body: 'Not Found',
    }));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    // Should handle gracefully
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-008: API returns 500 errors', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 500,
      body: 'Internal Server Error',
    }));

    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(2000);

    // Should show error message or fallback UI
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-009: API returns 401 Unauthorized', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 401,
      body: 'Unauthorized',
    }));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    // Should redirect to login or show auth error
  });

  test('NET-010: API returns 503 Service Unavailable', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 503,
      body: 'Service Unavailable',
    }));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-011: API returns malformed JSON', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: '{invalid json}',
    }));

    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(2000);

    // Should handle JSON parse errors
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-012: API returns empty response', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 200,
      body: '',
    }));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-013: API timeout simulation', async ({ page }) => {
    await page.route('**/api/**', async route => {
      // Never respond (timeout)
      await new Promise(resolve => setTimeout(resolve, 60000));
    });

    await page.goto('/dashboard', { timeout: 5000 }).catch(() => {});
    await page.waitForTimeout(2000);
  });

  // ===== MIXED CONTENT =====

  test('NET-014: Mixed HTTP/HTTPS resources', async ({ page }) => {
    let mixedContentWarnings = 0;

    page.on('console', msg => {
      if (msg.text().includes('mixed content')) {
        mixedContentWarnings++;
      }
    });

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    console.log(`Mixed content warnings: ${mixedContentWarnings}`);
  });

  // ===== RESOURCE LOADING FAILURES =====

  test('NET-015: CSS files fail to load', async ({ page }) => {
    await page.route('**/*.css', route => route.abort());

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    // Page should still be functional (unstyled)
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-016: JavaScript files fail to load', async ({ page }) => {
    await page.route('**/*.js', route => route.abort());

    await page.goto('/dashboard').catch(() => {});
    await page.waitForTimeout(2000);

    // Basic HTML should still render
    const bodyText = await page.textContent('body').catch(() => '');
    expect(bodyText).toBeTruthy();
  });

  test('NET-017: Images fail to load', async ({ page }) => {
    await page.route('**/*.{png,jpg,jpeg,gif,svg,webp}', route => route.abort());

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    // Should show broken image placeholders or fallbacks
    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-018: Fonts fail to load', async ({ page }) => {
    await page.route('**/*.{woff,woff2,ttf,eot}', route => route.abort());

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    // Should fallback to system fonts
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== CORS ERRORS =====

  test('NET-019: CORS errors on API requests', async ({ page }) => {
    await page.route('**/api/**', route => route.fulfill({
      status: 200,
      headers: {
        'Access-Control-Allow-Origin': 'https://evil.com',
      },
      body: '{"data": "test"}',
    }));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);
  });

  // ===== CONNECTION RESET =====

  test('NET-020: Connection reset during page load', async ({ page }) => {
    await page.route('**/*', route => route.abort('connectionreset'));

    await page.goto('/dashboard').catch(() => {});
    await page.waitForTimeout(2000);
  });

  test('NET-021: Connection refused', async ({ page }) => {
    await page.route('**/api/**', route => route.abort('connectionrefused'));

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== PARTIAL CONTENT LOADING =====

  test('NET-022: Only first 50% of resources load', async ({ page }) => {
    let requestCount = 0;

    await page.route('**/*', route => {
      requestCount++;
      if (requestCount % 2 === 0) {
        route.abort();
      } else {
        route.continue();
      }
    });

    await page.goto('/dashboard');
    await page.waitForTimeout(3000);

    await expect(page.locator('body')).toBeVisible();
  });

  test('NET-023: Random resource failures (30% fail)', async ({ page }) => {
    await page.route('**/*', route => {
      if (Math.random() < 0.3) {
        route.abort();
      } else {
        route.continue();
      }
    });

    await page.goto('/dashboard/analytics');
    await page.waitForTimeout(3000);

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== BANDWIDTH LIMITATIONS =====

  test('NET-024: Limited bandwidth (slow transfer)', async ({ page }) => {
    await page.route('**/*', async (route) => {
      const response = await route.fetch();
      const body = await response.body();

      // Simulate slow transfer by sending data in chunks
      const chunkSize = 1024; // 1KB chunks
      for (let i = 0; i < body.length; i += chunkSize) {
        await new Promise(resolve => setTimeout(resolve, 100)); // 100ms delay per chunk
      }

      await route.fulfill({ response });
    });

    await page.goto('/dashboard').catch(() => {});
    await page.waitForTimeout(5000);
  });

  // ===== DNS FAILURES =====

  test('NET-025: DNS resolution failure simulation', async ({ page }) => {
    await page.route('**/*', route => route.abort('namenotresolved'));

    await page.goto('/dashboard').catch(() => {});
    await page.waitForTimeout(2000);
  });

  // ===== RETRY LOGIC =====

  test('NET-026: API fails first 3 times, then succeeds', async ({ page }) => {
    let attemptCount = 0;

    await page.route('**/api/**', route => {
      attemptCount++;

      if (attemptCount < 3) {
        route.abort();
      } else {
        route.continue();
      }
    });

    await page.goto('/dashboard');
    await page.waitForTimeout(5000);

    // Should eventually load after retries
    console.log(`API attempts: ${attemptCount}`);
  });

  // ===== WEBSOCKET FAILURES =====

  test('NET-027: WebSocket connection failures', async ({ page }) => {
    // Block WebSocket connections
    await page.route('**/*', route => {
      if (route.request().url().includes('ws://') || route.request().url().includes('wss://')) {
        route.abort();
      } else {
        route.continue();
      }
    });

    await page.goto('/dashboard/copilot');
    await page.waitForTimeout(2000);

    // Should handle WebSocket failures gracefully
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== CONTENT DELIVERY NETWORK (CDN) FAILURES =====

  test('NET-028: CDN resources unavailable', async ({ page }) => {
    // Block common CDN domains
    await page.route('**/{cdn,fonts,static}.*', route => route.abort());

    await page.goto('/dashboard');
    await page.waitForTimeout(2000);

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== NETWORK SWITCHING =====

  test('NET-029: Switch from WiFi to mobile data mid-session', async ({ page, context }) => {
    await page.goto('/dashboard');

    // Simulate network switch by going offline briefly
    await context.setOffline(true);
    await page.waitForTimeout(2000);

    // Back online (simulating switch to mobile)
    await context.setOffline(false);
    await page.waitForTimeout(1000);

    await page.reload();
    await expect(page).toHaveURL('/dashboard');
  });

  test('NET-030: Complete network drop for 10 seconds', async ({ page, context }) => {
    await page.goto('/dashboard');

    // Drop network
    await context.setOffline(true);
    await page.waitForTimeout(10000);

    // Restore
    await context.setOffline(false);
    await page.reload();

    await expect(page.locator('body')).toBeVisible();
  });
});
