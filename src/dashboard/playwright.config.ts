import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',

  // Maximum time one test can run
  timeout: 60 * 1000,

  // Test execution settings
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,

  // Reporter configuration - detailed reporting for bug tracking
  reporter: [
    ['html', { outputFolder: 'test-results/html-report', open: 'never' }],
    ['json', { outputFile: 'test-results/test-results.json' }],
    ['junit', { outputFile: 'test-results/junit.xml' }],
    ['list'],
  ],

  use: {
    // Base URL for tests
    baseURL: 'http://localhost:3000',

    // Collect trace on failure for debugging
    trace: 'retain-on-failure',

    // Screenshot on failure
    screenshot: 'only-on-failure',

    // Video recording on failure
    video: 'retain-on-failure',

    // Maximum time each action can take
    actionTimeout: 10 * 1000,

    // Navigation timeout
    navigationTimeout: 30 * 1000,
  },

  // Configure projects for different browsers and scenarios
  projects: [
    // ===== DESKTOP BROWSERS =====
    {
      name: 'chromium-desktop',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1920, height: 1080 },
      },
    },
    {
      name: 'firefox-desktop',
      use: {
        ...devices['Desktop Firefox'],
        viewport: { width: 1920, height: 1080 },
      },
    },
    {
      name: 'webkit-desktop',
      use: {
        ...devices['Desktop Safari'],
        viewport: { width: 1920, height: 1080 },
      },
    },

    // ===== MOBILE DEVICES =====
    {
      name: 'mobile-chrome',
      use: {
        ...devices['Pixel 5'],
      },
    },
    {
      name: 'mobile-safari',
      use: {
        ...devices['iPhone 13'],
      },
    },

    // ===== TABLET DEVICES =====
    {
      name: 'tablet-ipad',
      use: {
        ...devices['iPad Pro'],
      },
    },

    // ===== NETWORK CONDITIONS =====
    {
      name: 'slow-3g',
      use: {
        ...devices['Desktop Chrome'],
        // Simulate slow 3G connection
        offline: false,
      },
    },
    {
      name: 'offline-mode',
      use: {
        ...devices['Desktop Chrome'],
        offline: true,
      },
    },

    // ===== ACCESSIBILITY TESTING =====
    {
      name: 'accessibility',
      use: {
        ...devices['Desktop Chrome'],
      },
      testMatch: '**/accessibility.spec.ts',
    },

    // ===== SECURITY TESTING =====
    {
      name: 'security',
      use: {
        ...devices['Desktop Chrome'],
      },
      testMatch: '**/security.spec.ts',
    },

    // ===== STRESS TESTING =====
    {
      name: 'stress',
      use: {
        ...devices['Desktop Chrome'],
      },
      testMatch: '**/stress.spec.ts',
    },
  ],

  // Web server configuration - auto-start dev server
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
    stdout: 'ignore',
    stderr: 'pipe',
  },
});
