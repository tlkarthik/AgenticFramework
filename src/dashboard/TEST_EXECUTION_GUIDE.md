# 🚀 TEST EXECUTION GUIDE

**Professional UI Testing Agent - Nexora Dashboard**

---

## 📦 PREREQUISITES

### 1. Install Dependencies

```bash
cd e:/Nexrora/Nexora/src/dashboard
npm install
npm run test:install
```

### 2. Verify Installation

```bash
npx playwright --version
# Should output: Version 1.60.0
```

---

## 🎯 RUNNING TESTS

### Quick Start (Recommended for First Time)

```bash
# Start dev server (Terminal 1)
npm run dev

# Run authentication tests only (Terminal 2)
npm run test:auth
```

### Full Test Suite

```bash
# Run ALL tests (300+ tests, ~15-30 minutes)
npm test

# View results
npm run test:report
```

---

## 📋 TEST CATEGORIES

### 1. Authentication Tests (20 tests, ~2 minutes)
```bash
npm run test:auth
```

**What's tested:**
- Demo mode login
- Logout functionality
- XSS attacks (10+ payloads)
- SQL injection
- Session management
- Browser navigation
- Responsive design
- Memory leaks

### 2. Dashboard Home Tests (30 tests, ~3 minutes)
```bash
npm run test:dashboard
```

**What's tested:**
- KPI cards
- Quick actions
- Console errors
- Network failures
- Crash scenarios
- Security (XSS, storage tampering)
- Performance benchmarks

### 3. Analytics Page Tests (40 tests, ~5 minutes)
```bash
npm run test:analytics
```

**What's tested:**
- Chart rendering
- Period selectors
- Data validation
- Responsive charts
- API failures
- Edge cases (zoom, rotation, context menu)

### 4. Onboarding Wizard Tests (30 tests, ~4 minutes)
```bash
npm run test:onboarding
```

**What's tested:**
- All 4 steps (Workspace, Connect, Features, Complete)
- Form validation
- Progress indicators
- Back/forward navigation
- XSS in inputs
- Memory leaks

### 5. Security Tests (30 tests, ~4 minutes)
```bash
npm run test:security
```

**What's tested:**
- XSS vulnerabilities
- SQL injection
- CSRF protection
- Authentication bypass
- Session hijacking
- File upload vulnerabilities
- Information disclosure
- Rate limiting

### 6. Network Failure Tests (30 tests, ~5 minutes)
```bash
npm run test:network
```

**What's tested:**
- Offline mode
- Slow 3G simulation
- API failures (404, 500, 503)
- Timeouts
- Connection reset
- Resource loading failures
- DNS failures
- WebSocket failures

### 7. Stress Tests (30 tests, ~6 minutes)
```bash
npm run test:stress
```

**What's tested:**
- Memory leaks
- Concurrent operations
- DOM manipulation (1000+ elements)
- Event listener buildup
- Long-running sessions
- Multiple tabs
- CPU-intensive operations

### 8. Accessibility Tests (30 tests, ~4 minutes)
```bash
npm run test:accessibility
```

**What's tested:**
- WCAG 2.1 AA compliance
- Keyboard navigation
- Screen reader support
- Focus management
- Color contrast
- Touch targets
- Semantic HTML

---

## 🌐 BROWSER-SPECIFIC TESTING

### Test on Chrome Only
```bash
npm run test:chrome
```

### Test on Firefox Only
```bash
npm run test:firefox
```

### Test on Safari Only
```bash
npm run test:safari
```

### Test on Mobile Devices
```bash
npm run test:mobile
```

### Test on All Browsers
```bash
npm run test:all
```

---

## 🎨 VISUAL TEST RUNNER (Recommended)

```bash
npm run test:ui
```

**Features:**
- ✅ Pick which tests to run
- ✅ Watch tests execute in real-time
- ✅ Time travel through test steps
- ✅ Inspect DOM at any point
- ✅ See network requests
- ✅ View console logs
- ✅ Re-run failed tests

---

## 🐛 DEBUGGING TESTS

### Run Tests in Headed Mode (See Browser)
```bash
npm run test:headed
```

### Debug Specific Test
```bash
npm run test:debug
```

This will:
- Open Playwright Inspector
- Pause before each action
- Allow step-through debugging
- Show locators
- Display console logs

### Debug Failing Test
```bash
npm run test:auth -- --debug
```

---

## 📊 TEST REPORTS

### View HTML Report (After Test Run)
```bash
npm run test:report
```

**Report includes:**
- ✅ Test pass/fail summary
- ✅ Execution time
- ✅ Screenshots of failures
- ✅ Video recordings
- ✅ Traces (step-by-step replay)
- ✅ Console logs
- ✅ Network requests

### Report Location
```
test-results/
├── html-report/          # Interactive HTML report
├── screenshots/          # Failure screenshots
├── videos/              # Test execution videos
├── traces/              # Playwright traces
├── test-results.json    # JSON report
└── junit.xml           # JUnit XML for CI/CD
```

---

## 🔍 FILTERING TESTS

### Run Single Test File
```bash
npx playwright test tests/auth.spec.ts
```

### Run Tests Matching Pattern
```bash
npx playwright test --grep "XSS"
```

### Skip Tests Matching Pattern
```bash
npx playwright test --grep-invert "stress"
```

### Run Tests by Tag
```bash
npx playwright test --grep "@smoke"
```

---

## ⚡ PARALLEL EXECUTION

### Run with Maximum Parallelism
```bash
npx playwright test --workers=8
```

### Run Tests Serially (One at a Time)
```bash
npx playwright test --workers=1
```

---

## 🎯 COMMON SCENARIOS

### Scenario 1: Quick Smoke Test (Before Commit)
```bash
npm run test:chrome -- --grep "AUTH-001|DASH-001"
```

### Scenario 2: Security Audit
```bash
npm run test:security
```

### Scenario 3: Performance Check
```bash
npm run test:dashboard -- --grep "performance"
```

### Scenario 4: Accessibility Audit
```bash
npm run test:accessibility
```

### Scenario 5: Full Regression (Before Deploy)
```bash
npm run test:all
```

---

## 🚨 TROUBLESHOOTING

### Issue: Tests Timeout

**Solution:**
```bash
# Increase timeout
npx playwright test --timeout=60000
```

### Issue: Dev Server Not Running

**Solution:**
```bash
# Start dev server first
npm run dev

# Then run tests in another terminal
npm test
```

### Issue: Browser Not Installed

**Solution:**
```bash
npm run test:install
```

### Issue: Port 3000 Already in Use

**Solution:**
```bash
# Kill process on port 3000 (Windows)
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or change port in package.json
"dev": "next dev -p 3001"
```

### Issue: Tests Fail Intermittently

**Solution:**
```bash
# Run with retries
npx playwright test --retries=2
```

### Issue: Slow Test Execution

**Solution:**
```bash
# Reduce parallel workers
npx playwright test --workers=2

# Or run specific tests
npm run test:auth
```

---

## 📈 INTERPRETING RESULTS

### ✅ All Tests Pass
```
✓ 280 passed (15m)
```
**Action:** Deploy with confidence!

### ⚠️ Some Tests Fail
```
✓ 270 passed
✗ 10 failed (see below)
```
**Action:**
1. Run `npm run test:report`
2. Review failed tests
3. Check screenshots/videos
4. Fix issues
5. Re-run: `npm test`

### 🔴 Many Tests Fail
```
✓ 100 passed
✗ 180 failed
```
**Action:**
1. Check if dev server is running
2. Verify dependencies installed
3. Check console for errors
4. Review recent code changes
5. Run one category at a time

---

## 🎓 BEST PRACTICES

### 1. Run Tests Before Commit
```bash
npm run test:chrome
```

### 2. Run Full Suite Before Deploy
```bash
npm test
```

### 3. Use UI Mode for Debugging
```bash
npm run test:ui
```

### 4. Keep Tests Fast
- Run only necessary tests during development
- Use full suite in CI/CD

### 5. Review Failures Immediately
```bash
npm run test:report
```

### 6. Update Tests When Features Change
- Keep tests in sync with code
- Remove obsolete tests
- Add tests for new features

---

## 📊 CI/CD INTEGRATION

### GitHub Actions (Recommended)

Create `.github/workflows/ui-tests.yml`:

```yaml
name: UI Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: 18

      - name: Install dependencies
        run: |
          cd src/dashboard
          npm ci

      - name: Install Playwright Browsers
        run: |
          cd src/dashboard
          npx playwright install --with-deps

      - name: Run tests
        run: |
          cd src/dashboard
          npm test

      - name: Upload test results
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: test-results
          path: src/dashboard/test-results/
          retention-days: 30
```

### Jenkins

```groovy
pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        sh 'cd src/dashboard && npm ci'
        sh 'cd src/dashboard && npx playwright install --with-deps'
      }
    }
    stage('Test') {
      steps {
        sh 'cd src/dashboard && npm test'
      }
    }
  }
  post {
    always {
      publishHTML([
        reportDir: 'src/dashboard/test-results/html-report',
        reportFiles: 'index.html',
        reportName: 'Playwright Test Report'
      ])
    }
  }
}
```

---

## 🔄 CONTINUOUS MONITORING

### Schedule Nightly Tests

**GitHub Actions:**
```yaml
on:
  schedule:
    - cron: '0 0 * * *'  # Run at midnight daily
```

**Jenkins:**
```groovy
triggers {
  cron('0 0 * * *')
}
```

---

## 📞 GETTING HELP

### Common Commands Cheat Sheet

```bash
# Install
npm install
npm run test:install

# Run Tests
npm test                  # All tests
npm run test:ui          # Visual runner
npm run test:headed      # See browser
npm run test:debug       # Debug mode

# Specific Categories
npm run test:auth        # Auth tests only
npm run test:security    # Security tests
npm run test:stress      # Stress tests

# Browsers
npm run test:chrome      # Chrome only
npm run test:firefox     # Firefox only
npm run test:mobile      # Mobile devices

# Reports
npm run test:report      # View HTML report
```

### Resources

- **Playwright Docs:** https://playwright.dev/
- **Test Files:** `src/dashboard/tests/`
- **Configuration:** `src/dashboard/playwright.config.ts`
- **Bug Reports:** `src/dashboard/tests/BUG_REPORT_TEMPLATE.md`

---

## ✅ CHECKLIST

Before running tests:
- [ ] Dev server is running (`npm run dev`)
- [ ] Playwright installed (`npm run test:install`)
- [ ] Port 3000 is available
- [ ] Dependencies installed (`npm install`)

After tests complete:
- [ ] Review test report (`npm run test:report`)
- [ ] Check failed tests
- [ ] View screenshots/videos if failures
- [ ] File bug reports for issues
- [ ] Fix issues and re-run tests

---

## 🎯 NEXT STEPS

1. **Run your first test:**
   ```bash
   npm run test:auth
   ```

2. **View the results:**
   ```bash
   npm run test:report
   ```

3. **Explore UI mode:**
   ```bash
   npm run test:ui
   ```

4. **Run full suite:**
   ```bash
   npm test
   ```

---

**Happy Testing! 🚀**

Testing is not about finding bugs—it's about building confidence in your application.
