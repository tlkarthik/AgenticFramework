# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth.spec.ts >> Authentication - EXTREME TESTING >> AUTH-001: Demo mode login should work
- Location: tests\auth.spec.ts:7:7

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('button', { name: /enter demo mode/i })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" with timeout 5000ms
  - waiting for getByRole('button', { name: /enter demo mode/i })

```

```yaml
- heading "Nexora" [level=1]
- paragraph: Welcome back
- text: Email
- textbox "Email":
  - /placeholder: you@example.com
- text: Password
- textbox "Password":
  - /placeholder: ••••••••
- button "Sign In"
- button "Don't have an account? Sign up"
- img
- text: No credit card
- img
- text: Free trial
- alert
```

# Test source

```ts
  1   | import { test, expect, Page } from '@playwright/test';
  2   | 
  3   | test.describe('Authentication - EXTREME TESTING', () => {
  4   | 
  5   |   // ===== BASIC FUNCTIONALITY =====
  6   | 
  7   |   test('AUTH-001: Demo mode login should work', async ({ page }) => {
  8   |     await page.goto('/login');
  9   | 
  10  |     // Check if demo mode button exists
  11  |     const demoButton = page.getByRole('button', { name: /enter demo mode/i });
> 12  |     await expect(demoButton).toBeVisible();
      |                              ^ Error: expect(locator).toBeVisible() failed
  13  | 
  14  |     // Click and verify redirect
  15  |     await demoButton.click();
  16  |     await expect(page).toHaveURL('/dashboard');
  17  |   });
  18  | 
  19  |   test('AUTH-002: Logout functionality should work', async ({ page }) => {
  20  |     // Login first
  21  |     await page.goto('/login');
  22  |     await page.getByRole('button', { name: /enter demo mode/i }).click();
  23  |     await page.waitForURL('/dashboard');
  24  | 
  25  |     // Find and click logout button
  26  |     const logoutButton = page.getByRole('button', { name: /logout/i });
  27  |     await expect(logoutButton).toBeVisible();
  28  |     await logoutButton.click();
  29  | 
  30  |     // Should redirect to login
  31  |     await expect(page).toHaveURL('/login');
  32  |   });
  33  | 
  34  |   // ===== SECURITY TESTS =====
  35  | 
  36  |   test('AUTH-003: XSS - Login page should sanitize malicious input', async ({ page }) => {
  37  |     await page.goto('/login');
  38  | 
  39  |     // Try XSS payloads in any input fields
  40  |     const inputs = await page.locator('input').all();
  41  |     const xssPayloads = [
  42  |       '<script>alert("XSS")</script>',
  43  |       '"><script>alert(String.fromCharCode(88,83,83))</script>',
  44  |       '<img src=x onerror=alert("XSS")>',
  45  |       'javascript:alert("XSS")',
  46  |       '<svg/onload=alert("XSS")>',
  47  |     ];
  48  | 
  49  |     for (const input of inputs) {
  50  |       for (const payload of xssPayloads) {
  51  |         await input.fill(payload);
  52  | 
  53  |         // Check that script doesn't execute (no alert dialog)
  54  |         page.on('dialog', () => {
  55  |           throw new Error('XSS VULNERABILITY: Alert dialog appeared!');
  56  |         });
  57  | 
  58  |         await page.waitForTimeout(500);
  59  |       }
  60  |     }
  61  |   });
  62  | 
  63  |   test('AUTH-004: SQL Injection - Input fields should not execute SQL', async ({ page }) => {
  64  |     await page.goto('/login');
  65  | 
  66  |     const sqlPayloads = [
  67  |       "' OR '1'='1",
  68  |       "admin'--",
  69  |       "' OR '1'='1' --",
  70  |       "' UNION SELECT NULL--",
  71  |       "1' OR '1' = '1')) /*",
  72  |     ];
  73  | 
  74  |     const inputs = await page.locator('input').all();
  75  | 
  76  |     for (const input of inputs) {
  77  |       for (const payload of sqlPayloads) {
  78  |         await input.fill(payload);
  79  | 
  80  |         // Try to submit if there's a form
  81  |         const submitBtn = page.locator('button[type="submit"]').first();
  82  |         if (await submitBtn.isVisible()) {
  83  |           await submitBtn.click();
  84  |           await page.waitForTimeout(500);
  85  | 
  86  |           // Should not bypass authentication or cause errors
  87  |           const url = page.url();
  88  |           expect(url).not.toContain('/dashboard');
  89  |         }
  90  |       }
  91  |     }
  92  |   });
  93  | 
  94  |   test('AUTH-005: Session persistence after page refresh', async ({ page }) => {
  95  |     // Login
  96  |     await page.goto('/login');
  97  |     await page.getByRole('button', { name: /enter demo mode/i }).click();
  98  |     await page.waitForURL('/dashboard');
  99  | 
  100 |     // Refresh page
  101 |     await page.reload();
  102 | 
  103 |     // Should still be on dashboard (not redirected to login)
  104 |     await expect(page).toHaveURL('/dashboard');
  105 |   });
  106 | 
  107 |   test('AUTH-006: Multiple rapid login attempts', async ({ page }) => {
  108 |     for (let i = 0; i < 10; i++) {
  109 |       await page.goto('/login');
  110 |       const demoButton = page.getByRole('button', { name: /enter demo mode/i });
  111 |       await demoButton.click();
  112 |       await page.waitForURL('/dashboard', { timeout: 5000 });
```