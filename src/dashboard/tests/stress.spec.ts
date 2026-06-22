import { test, expect } from '@playwright/test';

test.describe('Stress Testing - EXTREME', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: /enter demo mode/i }).click();
    await page.waitForURL('/dashboard');
  });

  // ===== MEMORY LEAKS =====

  test('STRESS-001: Memory leak - 100 page refreshes', async ({ page }) => {
    for (let i = 0; i < 100; i++) {
      await page.reload({ waitUntil: 'domcontentloaded' });
      await page.waitForTimeout(500);

      if (i % 10 === 0) {
        console.log(`Refresh ${i}/100`);
      }
    }

    await expect(page).toHaveURL('/dashboard');
  });

  test('STRESS-002: Memory leak - rapid page navigation', async ({ page }) => {
    const pages = [
      '/dashboard',
      '/dashboard/analytics',
      '/dashboard/team',
      '/dashboard/settings',
      '/dashboard/copilot',
    ];

    for (let i = 0; i < 50; i++) {
      const randomPage = pages[i % pages.length];
      await page.goto(randomPage);
      await page.waitForTimeout(500);
    }

    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-003: Memory leak - create and destroy elements', async ({ page }) => {
    await page.goto('/dashboard');

    for (let i = 0; i < 500; i++) {
      await page.evaluate(() => {
        const div = document.createElement('div');
        div.innerHTML = '<p>Test element</p>';
        document.body.appendChild(div);
        div.remove();
      });
    }

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== CONCURRENT OPERATIONS =====

  test('STRESS-004: Simultaneous button clicks across page', async ({ page }) => {
    await page.goto('/dashboard');

    const buttons = await page.locator('button').all();
    const clicks = buttons.map(btn => btn.click({ force: true }).catch(() => {}));

    await Promise.all(clicks);
    await page.waitForTimeout(2000);

    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-005: Rapid input field changes', async ({ page }) => {
    await page.goto('/dashboard/settings');

    const inputs = await page.locator('input').all();

    for (let i = 0; i < 100; i++) {
      for (const input of inputs.slice(0, 5)) {
        await input.fill(`Value ${i}`);
      }
    }

    await expect(page).toHaveURL('/dashboard/settings');
  });

  test('STRESS-006: Massive DOM manipulation', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      for (let i = 0; i < 1000; i++) {
        const div = document.createElement('div');
        div.textContent = `Item ${i}`;
        div.className = 'test-item';
        document.body.appendChild(div);
      }
    });

    await page.waitForTimeout(2000);

    // Page should still be responsive
    await expect(page.locator('body')).toBeVisible();

    // Cleanup
    await page.evaluate(() => {
      document.querySelectorAll('.test-item').forEach(el => el.remove());
    });
  });

  // ===== EVENT LISTENERS =====

  test('STRESS-007: Add thousands of event listeners', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      const button = document.querySelector('button');
      if (button) {
        for (let i = 0; i < 5000; i++) {
          button.addEventListener('click', () => {});
        }
      }
    });

    await page.waitForTimeout(2000);
    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-008: Trigger thousands of custom events', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      for (let i = 0; i < 10000; i++) {
        const event = new CustomEvent('test-event', { detail: i });
        document.dispatchEvent(event);
      }
    });

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== SCROLL STRESS =====

  test('STRESS-009: Infinite scroll simulation', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    for (let i = 0; i < 100; i++) {
      await page.evaluate(() => window.scrollBy(0, 100));
      await page.waitForTimeout(50);
    }

    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(1000);

    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-010: Rapid scroll up and down', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    for (let i = 0; i < 50; i++) {
      await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
      await page.waitForTimeout(100);
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.waitForTimeout(100);
    }

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== ANIMATION STRESS =====

  test('STRESS-011: Trigger multiple animations simultaneously', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      const elements = document.querySelectorAll('div, button');
      elements.forEach(el => {
        (el as HTMLElement).style.transition = 'all 0.3s';
        (el as HTMLElement).style.transform = 'scale(1.1)';
      });

      setTimeout(() => {
        elements.forEach(el => {
          (el as HTMLElement).style.transform = 'scale(1)';
        });
      }, 100);
    });

    await page.waitForTimeout(2000);
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== LONG-RUNNING OPERATIONS =====

  test('STRESS-012: Keep page open for 5 minutes', async ({ page }) => {
    await page.goto('/dashboard');

    // Simulate user activity
    for (let i = 0; i < 60; i++) {
      await page.mouse.move(Math.random() * 1000, Math.random() * 800);
      await page.waitForTimeout(5000); // Every 5 seconds

      if (i % 12 === 0) {
        console.log(`Time elapsed: ${i * 5} seconds`);
      }
    }

    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-013: Rapid tab switching', async ({ page, context }) => {
    const tabs = [];

    // Open 10 tabs
    for (let i = 0; i < 10; i++) {
      const newPage = await context.newPage();
      await newPage.goto('/dashboard');
      tabs.push(newPage);
    }

    // Switch between tabs rapidly
    for (let i = 0; i < 50; i++) {
      const randomTab = tabs[i % tabs.length];
      await randomTab.bringToFront();
      await randomTab.waitForTimeout(200);
    }

    // Close all tabs
    for (const tab of tabs) {
      await tab.close();
    }
  });

  // ===== DATA VOLUME STRESS =====

  test('STRESS-014: Render large table with 1000 rows', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    await page.evaluate(() => {
      const table = document.createElement('table');
      for (let i = 0; i < 1000; i++) {
        const row = table.insertRow();
        for (let j = 0; j < 5; j++) {
          const cell = row.insertCell();
          cell.textContent = `Cell ${i}-${j}`;
        }
      }
      document.body.appendChild(table);
    });

    await page.waitForTimeout(3000);

    // Should handle large DOM
    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-015: Insert 10,000 text nodes', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      const container = document.createElement('div');
      for (let i = 0; i < 10000; i++) {
        const textNode = document.createTextNode(`Text ${i} `);
        container.appendChild(textNode);
      }
      document.body.appendChild(container);
    });

    await page.waitForTimeout(2000);
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== BROWSER RESOURCE LIMITS =====

  test('STRESS-016: Maximum local storage usage', async ({ page }) => {
    await page.goto('/dashboard');

    try {
      await page.evaluate(() => {
        const largeData = 'x'.repeat(1024 * 1024); // 1MB
        for (let i = 0; i < 10; i++) {
          localStorage.setItem(`data-${i}`, largeData);
        }
      });
    } catch (e) {
      console.log('LocalStorage limit reached (expected)');
    }

    await expect(page.locator('body')).toBeVisible();

    // Cleanup
    await page.evaluate(() => localStorage.clear());
  });

  test('STRESS-017: Maximum cookie count', async ({ page, context }) => {
    await page.goto('/dashboard');

    try {
      for (let i = 0; i < 200; i++) {
        await context.addCookies([{
          name: `cookie-${i}`,
          value: `value-${i}`,
          domain: 'localhost',
          path: '/',
        }]);
      }
    } catch (e) {
      console.log('Cookie limit reached');
    }

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== CPU INTENSIVE OPERATIONS =====

  test('STRESS-018: Heavy computation in browser', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      // Fibonacci calculation (CPU intensive)
      function fib(n: number): number {
        if (n <= 1) return n;
        return fib(n - 1) + fib(n - 2);
      }

      for (let i = 0; i < 30; i++) {
        fib(20);
      }
    });

    await page.waitForTimeout(2000);
    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-019: Complex regex operations', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      const text = 'a'.repeat(10000);
      const regex = /(a+)+b/;

      try {
        // This can cause catastrophic backtracking
        for (let i = 0; i < 10; i++) {
          text.match(regex);
        }
      } catch (e) {
        console.log('Regex complexity handled');
      }
    });

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== FORM SUBMISSION SPAM =====

  test('STRESS-020: Submit form 100 times', async ({ page }) => {
    await page.goto('/onboarding/workspace');
    await page.waitForTimeout(1000);

    const submitBtn = page.locator('button[type="submit"], button:has-text("Continue")').first();

    for (let i = 0; i < 100; i++) {
      await submitBtn.click({ force: true }).catch(() => {});
      await page.waitForTimeout(50);
    }

    await page.waitForTimeout(2000);
  });

  // ===== MODAL SPAM =====

  test('STRESS-021: Open and close modal 50 times', async ({ page }) => {
    await page.goto('/dashboard/team');
    await page.waitForTimeout(1000);

    for (let i = 0; i < 50; i++) {
      // Open modal
      const inviteBtn = page.getByRole('button', { name: /invite/i });
      if (await inviteBtn.isVisible()) {
        await inviteBtn.click();
        await page.waitForTimeout(300);

        // Close modal
        const closeBtn = page.locator('button:has-text("Cancel"), [aria-label="Close"]').first();
        if (await closeBtn.isVisible()) {
          await closeBtn.click();
          await page.waitForTimeout(300);
        }
      }
    }

    await expect(page).toHaveURL('/dashboard/team');
  });

  // ===== KEYBOARD EVENT SPAM =====

  test('STRESS-022: Send 1000 keyboard events', async ({ page }) => {
    await page.goto('/dashboard/copilot');

    const input = page.locator('input, textarea').first();
    if (await input.isVisible()) {
      await input.focus();

      for (let i = 0; i < 1000; i++) {
        await page.keyboard.press('a');
      }

      await page.waitForTimeout(2000);
    }

    await expect(page).toHaveURL('/dashboard/copilot');
  });

  // ===== MOUSE EVENT SPAM =====

  test('STRESS-023: 10,000 mouse movements', async ({ page }) => {
    await page.goto('/dashboard');

    for (let i = 0; i < 10000; i++) {
      await page.mouse.move(
        Math.random() * 1920,
        Math.random() * 1080
      );
    }

    await expect(page.locator('body')).toBeVisible();
  });

  test('STRESS-024: Rapid clicking everywhere', async ({ page }) => {
    await page.goto('/dashboard/analytics');

    for (let i = 0; i < 500; i++) {
      await page.mouse.click(
        Math.random() * 1920,
        Math.random() * 1080
      );
    }

    await page.waitForTimeout(2000);
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== WINDOW RESIZE STRESS =====

  test('STRESS-025: Rapid window resizing', async ({ page }) => {
    await page.goto('/dashboard');

    const sizes = [
      { width: 1920, height: 1080 },
      { width: 1366, height: 768 },
      { width: 768, height: 1024 },
      { width: 375, height: 667 },
    ];

    for (let i = 0; i < 50; i++) {
      const size = sizes[i % sizes.length];
      await page.setViewportSize(size);
      await page.waitForTimeout(100);
    }

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== FOCUS TRAP =====

  test('STRESS-026: Tab through 1000 times', async ({ page }) => {
    await page.goto('/dashboard');

    for (let i = 0; i < 1000; i++) {
      await page.keyboard.press('Tab');
    }

    await expect(page.locator('body')).toBeVisible();
  });

  // ===== COPY/PASTE SPAM =====

  test('STRESS-027: Copy/paste large text 100 times', async ({ page }) => {
    await page.goto('/dashboard/copilot');

    const input = page.locator('input, textarea').first();
    if (await input.isVisible()) {
      await input.focus();

      const largeText = 'A'.repeat(10000);

      for (let i = 0; i < 100; i++) {
        await input.fill(largeText);
        await page.waitForTimeout(50);
      }
    }

    await expect(page).toHaveURL('/dashboard/copilot');
  });

  // ===== NETWORK SPAM =====

  test('STRESS-028: Trigger 1000 image loads', async ({ page }) => {
    await page.goto('/dashboard');

    await page.evaluate(() => {
      for (let i = 0; i < 1000; i++) {
        const img = document.createElement('img');
        img.src = `https://via.placeholder.com/1x1?${i}`;
        img.style.display = 'none';
        document.body.appendChild(img);
      }
    });

    await page.waitForTimeout(5000);
    await expect(page.locator('body')).toBeVisible();
  });

  // ===== MULTI-TAB STRESS =====

  test('STRESS-029: Open 20 tabs simultaneously', async ({ context }) => {
    const tabs = [];

    for (let i = 0; i < 20; i++) {
      const page = await context.newPage();
      tabs.push(page.goto('/dashboard'));
    }

    await Promise.all(tabs);

    // Close all tabs
    const pages = context.pages();
    for (const page of pages) {
      await page.close().catch(() => {});
    }
  });

  test('STRESS-030: Concurrent operations across 5 pages', async ({ context }) => {
    const pages = [];

    // Open 5 pages
    for (let i = 0; i < 5; i++) {
      const page = await context.newPage();
      await page.goto('/dashboard');
      pages.push(page);
    }

    // Perform operations on all pages simultaneously
    const operations = pages.map(page =>
      page.evaluate(() => {
        for (let i = 0; i < 100; i++) {
          const div = document.createElement('div');
          div.textContent = `Item ${i}`;
          document.body.appendChild(div);
        }
      })
    );

    await Promise.all(operations);

    // Close all
    for (const page of pages) {
      await page.close();
    }
  });
});
