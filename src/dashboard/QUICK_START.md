# ⚡ QUICK START - UI Testing

**Get testing in 60 seconds!**

---

## 📦 Setup (First Time Only)

```bash
cd e:/Nexrora/Nexora/src/dashboard
npm install
npm run test:install
```

---

## 🚀 Run Tests

### Option 1: Visual UI Mode (RECOMMENDED)
```bash
# Terminal 1: Start dev server
npm run dev

# Terminal 2: Open test UI
npm run test:ui
```

**Click tests to run. See everything in real-time!**

---

### Option 2: Quick Smoke Test
```bash
npm run test:auth
```

**Runs 20 authentication tests in ~2 minutes**

---

### Option 3: Full Test Suite
```bash
npm test
```

**Runs 240+ tests in ~15-30 minutes**

---

## 📊 View Results

```bash
npm run test:report
```

**Opens interactive HTML report with:**
- ✅ Pass/fail summary
- 📸 Screenshots of failures
- 🎥 Videos of test execution
- 📋 Traces (step-by-step replay)

---

## 🎯 Test Categories

| Command | Tests | Time |
|---------|-------|------|
| `npm run test:auth` | 20 | 2 min |
| `npm run test:dashboard` | 30 | 3 min |
| `npm run test:analytics` | 40 | 5 min |
| `npm run test:onboarding` | 30 | 4 min |
| `npm run test:security` | 30 | 4 min |
| `npm run test:network` | 30 | 5 min |
| `npm run test:stress` | 30 | 6 min |
| `npm run test:accessibility` | 30 | 4 min |

---

## 🐛 Debug Failing Test

```bash
npm run test:debug
```

**Opens Playwright Inspector:**
- Pause before each action
- Step through test
- Inspect DOM
- View console logs

---

## 📚 Documentation

- **Full Guide:** `TESTING_FRAMEWORK.md`
- **Execution Steps:** `TEST_EXECUTION_GUIDE.md`
- **Bug Reports:** `BUG_REPORT_TEMPLATE.md`
- **Summary:** `TESTING_IMPLEMENTATION_COMPLETE.md`

---

## ⚡ Most Common Commands

```bash
# Install
npm run test:install

# Run with UI (best for debugging)
npm run test:ui

# Run specific category
npm run test:security

# See browser in action
npm run test:headed

# View report
npm run test:report

# Debug mode
npm run test:debug

# All tests
npm test
```

---

## 🎯 Testing 240+ Scenarios

✅ **Authentication** (XSS, SQL injection, session hijacking)  
✅ **Security** (8 XSS vectors, 7 SQL patterns, CSRF)  
✅ **Network** (Offline, slow 3G, API failures)  
✅ **Stress** (Memory leaks, 1000+ DOM elements, 20 tabs)  
✅ **Accessibility** (WCAG 2.1 AA, keyboard nav, screen readers)  
✅ **Responsive** (Mobile, tablet, desktop, rotation)  
✅ **Browsers** (Chrome, Firefox, Safari, Edge)

---

## 🚨 Common Issues

**Tests timeout?**
```bash
npx playwright test --timeout=60000
```

**Port 3000 in use?**
```bash
# Kill process
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

**Browser not installed?**
```bash
npm run test:install
```

---

**That's it! Start testing now! 🚀**

```bash
npm run test:ui
```
