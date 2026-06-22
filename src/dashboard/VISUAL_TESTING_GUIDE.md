# 🎥 VISUAL TESTING GUIDE - See Tests Run Live!

**Watch Browser Automation in Real-Time + Video Proof of Bugs**

---

## 🎯 **3 WAYS TO SEE VISUAL PROOF**

---

## 🌟 **OPTION 1: PLAYWRIGHT UI MODE (BEST!)**

**This opens a visual interface where you can:**
- ✅ See browser in real-time
- ✅ Watch every step
- ✅ Pause and replay
- ✅ Inspect DOM at any point
- ✅ See network requests
- ✅ Time-travel through test

### **Run It:**

```bash
cd e:/Nexrora/Nexora/src/dashboard

# Open UI mode
npm run test:ui
```

**What You'll See:**

1. **Playwright UI Opens** - Visual test runner interface
2. **Pick a test** - Click on "AUTH-001: Demo mode login"
3. **Click Play** - Watch the browser open automatically
4. **See it Live** - Browser navigates to login page
5. **See the Bug** - Test looks for demo button (NOT FOUND)
6. **See the Failure** - Test fails with screenshot

**Screenshot of Playwright UI:**
```
┌─────────────────────────────────────────┐
│  Playwright Test Runner                │
│                                         │
│  ▶ AUTH-001: Demo mode login          │
│    └─ Browser: Chrome                  │
│    └─ Status: Failed ❌                │
│    └─ Error: Button not found          │
│                                         │
│  [Video Preview]                        │
│  [Screenshot]                           │
│  [Network Tab]                          │
│  [Console Logs]                         │
└─────────────────────────────────────────┘
```

---

## 🖥️ **OPTION 2: HEADED MODE (See Browser)**

**This opens the actual browser so you can watch:**

```bash
cd e:/Nexrora/Nexora/src/dashboard

# Run with visible browser
npm run test:headed
```

**What Happens:**

1. ✅ **Chrome browser opens** (you see it!)
2. ✅ **Navigates to http://localhost:3000/login**
3. ✅ **You see the login page**
4. ✅ **Test looks for "Enter Demo Mode" button**
5. ✅ **Button NOT FOUND - you see the actual page**
6. ✅ **Test fails - browser closes**
7. ✅ **Screenshot + video saved automatically**

**You literally watch the automation happen!**

---

## 📹 **OPTION 3: VIEW RECORDED VIDEOS (After Test Runs)**

Every failed test **automatically records a video**!

### **Step 1: Run Tests**

```bash
cd e:/Nexrora/Nexora/src/dashboard
npm run test:auth
```

Tests run and fail (because demo button missing)

### **Step 2: Open Test Report**

```bash
npm run test:report
```

**This opens an interactive HTML report with:**
- ✅ List of all tests (passed/failed)
- ✅ Click failed test
- ✅ **VIDEO PLAYS AUTOMATICALLY**
- ✅ Screenshot of failure
- ✅ Full trace (step-by-step replay)

### **Step 3: View Videos Directly**

Videos are saved here:

```
e:\Nexrora\Nexora\src\dashboard\test-results\
├── auth-Authentication-...-chromium-desktop\
│   ├── video.webm          ← VIDEO HERE!
│   ├── test-failed-1.png   ← SCREENSHOT HERE!
│   └── trace.zip           ← TRACE HERE!
│
└── html-report\
    └── index.html          ← INTERACTIVE REPORT!
```

**Open the video:**

```bash
# Option 1: Double-click in File Explorer
File Explorer → Navigate to folder → Double-click video.webm

# Option 2: Via command
cd e:/Nexrora/Nexora/src/dashboard
explorer test-results
```

---

## 🎬 **WHAT THE VIDEO SHOWS**

### **Video Recording Includes:**

1. ✅ **Browser opening**
2. ✅ **Navigation to /login**
3. ✅ **Login page rendering**
4. ✅ **Test looking for demo button**
5. ✅ **Timeout waiting for button**
6. ✅ **Test failing**
7. ✅ **Screenshot captured**

**Example Timeline:**
```
0:00 - Browser opens
0:01 - Navigate to http://localhost:3000/login
0:02 - Page loads (shows email/password form)
0:03 - Test looks for "Enter Demo Mode" button
0:04 - Waiting...
0:05 - Waiting...
0:10 - Timeout! Button not found
0:11 - Test FAILS
0:12 - Screenshot captured
0:13 - Video saved
```

---

## 📸 **VIEW SCREENSHOTS**

Screenshots are captured automatically on failure!

### **Location:**

```
e:\Nexrora\Nexora\src\dashboard\test-results\
└── auth-Authentication-...-chromium-desktop\
    └── test-failed-1.png
```

### **Open Screenshot:**

```bash
# Navigate to folder
cd e:/Nexrora/Nexora/src/dashboard
explorer test-results

# Find folder with test name
# Open .png file
```

**Screenshot Shows:**
- ✅ Exact moment of failure
- ✅ What the login page looks like
- ✅ Email/password form visible
- ✅ **NO demo mode button** (the bug!)

---

## 🔍 **TRACE VIEWER (Time Travel Debugging)**

**Most powerful feature!**

### **What is Trace?**

A **step-by-step recording** of:
- Every action taken
- Every assertion checked
- DOM state at each step
- Network requests
- Console logs
- Screenshots at each step

### **How to View:**

```bash
cd e:/Nexrora/Nexora/src/dashboard

# Find trace file
find test-results -name "trace.zip"

# Open in Playwright Trace Viewer
npx playwright show-trace test-results/.../trace.zip
```

**This opens an interactive viewer where you can:**
- ⏮️ Rewind test execution
- ⏯️ Pause at any moment
- ⏭️ Fast forward
- 🔍 Inspect DOM at exact moment
- 📊 See network requests
- 📝 Read console logs
- 📸 See screenshots

**Example Trace Viewer Interface:**
```
┌─────────────────────────────────────────────────────┐
│  Playwright Trace Viewer                            │
│                                                      │
│  Timeline: [===●================]                   │
│            0s  2s  4s  6s  8s  10s                  │
│                                                      │
│  Step 3: page.getByRole('button', { name: /demo/ })│
│  Status: ❌ Failed                                  │
│  Error: Element not found                           │
│                                                      │
│  [Screenshot]        [DOM Tree]      [Network]      │
│  [Console Logs]      [Source Code]   [Metadata]    │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 **COMPLETE VISUAL TESTING WORKFLOW**

### **Recommended: Use Playwright UI Mode**

```bash
# 1. Start dev server (Terminal 1)
cd e:/Nexrora/Nexora/src/dashboard
npm run dev

# 2. Open Playwright UI (Terminal 2)
npm run test:ui

# 3. In UI:
#    - Click on test to run
#    - Watch browser open
#    - See test execute live
#    - View failure in real-time
#    - Replay and debug
```

### **Alternative: Run Tests + View Report**

```bash
# 1. Run tests
npm run test:auth

# 2. View report
npm run test:report

# 3. In report:
#    - Click failed test
#    - Video plays automatically
#    - View screenshot
#    - Open trace for details
```

---

## 🎥 **RECORDING A CUSTOM VIDEO FOR BUG REPORT**

Want to record your own video showing the bug?

### **Method 1: Screen Recording While Test Runs**

```bash
# 1. Start screen recording (Windows)
Win + G → Start Recording

# 2. Run test in headed mode
npm run test:headed -- tests/auth.spec.ts --grep "AUTH-001"

# 3. Watch browser open and test fail
# 4. Stop recording
# 5. Save video as evidence
```

### **Method 2: Use OBS Studio**

```bash
# 1. Install OBS Studio (free)
# 2. Set recording area to browser window
# 3. Start recording
# 4. Run: npm run test:headed
# 5. Watch automation
# 6. Stop recording
# 7. Export video
```

### **Method 3: Use Playwright's Video (Automatic)**

```bash
# Video is AUTOMATICALLY recorded on failure!
# Just run the test:
npm run test:auth

# Video saved to:
test-results/.../video.webm
```

---

## 📂 **FILE LOCATIONS**

### **After Running Tests:**

```
e:\Nexrora\Nexora\src\dashboard\
└── test-results\
    ├── html-report\
    │   └── index.html              ← Open this!
    │
    └── auth-Authentication-...\
        ├── video.webm              ← Video proof!
        ├── test-failed-1.png       ← Screenshot!
        └── trace.zip               ← Trace file!
```

### **Open Everything:**

```bash
# HTML Report (includes everything)
npm run test:report

# Or manually:
cd e:/Nexrora/Nexora/src/dashboard
explorer test-results\html-report
# Double-click index.html
```

---

## 🎬 **DEMO: WATCH TEST RUN NOW**

### **Quick 3-Step Demo:**

```bash
# Terminal 1: Start server (if not running)
cd e:/Nexrora/Nexora/src/dashboard
npm run dev

# Terminal 2: Run ONE test with browser visible
cd e:/Nexrora/Nexora/src/dashboard
npx playwright test tests/auth.spec.ts --headed --grep "AUTH-001" --workers=1

# Watch:
# - Browser opens
# - Navigates to /login
# - Looks for demo button
# - Fails (button not found)
# - Screenshot captured
# - Video saved
```

**Duration:** ~15 seconds  
**You will SEE:** The browser open, the test run, and the failure happen!

---

## 🚀 **ADVANCED: SLOW MOTION MODE**

Want to see tests run in **SLOW MOTION**?

```bash
cd e:/Nexrora/Nexora/src/dashboard

# Run with 1000ms delay between actions
npx playwright test tests/auth.spec.ts --headed --slow-mo=1000 --grep "AUTH-001"
```

**Now you see:**
- Each action takes 1 second
- You can watch everything happen
- Perfect for debugging
- Great for demos

---

## 🎯 **COMMANDS SUMMARY**

```bash
# Best: Visual UI mode
npm run test:ui

# Alternative: Headed mode (see browser)
npm run test:headed

# Run tests + auto-record videos
npm run test:auth

# View all evidence
npm run test:report

# Open trace viewer
npx playwright show-trace test-results/.../trace.zip

# Slow motion (see every action)
npx playwright test --headed --slow-mo=1000
```

---

## 📹 **VIDEO FORMATS CAPTURED**

| Format | Purpose | Where |
|--------|---------|-------|
| `.webm` | Video recording | `test-results/.../video.webm` |
| `.png` | Screenshot | `test-results/.../test-failed-1.png` |
| `.zip` | Trace file | `test-results/.../trace.zip` |
| `.html` | Interactive report | `test-results/html-report/index.html` |

**All formats play in:**
- Chrome browser
- Firefox browser
- VLC Media Player
- Windows Media Player

---

## 🎥 **WHAT YOU'LL SEE IN THE VIDEO**

### **BUG-001: Demo Mode Button Missing**

**Video Timeline:**
```
00:00 - Browser launches (Chrome)
00:01 - Navigate to http://localhost:3000/login
00:02 - Login page loads
00:03 - Email field visible ✅
00:04 - Password field visible ✅
00:05 - Sign in button visible ✅
00:06 - Test looks for "Enter Demo Mode" button
00:07 - Waiting...
00:08 - Waiting...
00:09 - Waiting...
00:10 - ❌ TIMEOUT! Button not found
00:11 - Screenshot captured (shows page without button)
00:12 - Test marked as FAILED
00:13 - Video saved
```

**Screenshot Shows:**
- Login page with email/password form
- NO demo mode button (THE BUG!)
- Clean UI, but missing critical element

---

## ✅ **VERIFICATION CHECKLIST**

Before claiming "no visual proof":

- [ ] Ran tests: `npm run test:auth`
- [ ] Opened report: `npm run test:report`
- [ ] Clicked failed test in report
- [ ] Video played in browser
- [ ] Viewed screenshot
- [ ] Opened trace viewer
- [ ] Saw folder: `test-results/`
- [ ] Found `.webm` video files
- [ ] Found `.png` screenshot files

**If you see all above:** ✅ You have complete visual proof!

---

## 🎯 **TRY IT NOW**

### **Right Now - 30 Seconds:**

```bash
cd e:/Nexrora/Nexora/src/dashboard
npm run test:ui
```

**Then:**
1. Click "AUTH-001" test
2. Click ▶ Play button
3. Watch browser open
4. See test run live
5. Watch it fail
6. View screenshot

**You will SEE the bug in real-time!**

---

## 📞 **TROUBLESHOOTING**

### **"I don't see the browser"**

**Solution:**
```bash
# Use headed mode
npm run test:headed
```

### **"Where are the videos?"**

**Solution:**
```bash
cd e:/Nexrora/Nexora/src/dashboard
ls test-results/
# Or
npm run test:report
```

### **"Can't open video file"**

**Solution:**
- Right-click video.webm
- Open with → Chrome browser
- Or install VLC Media Player

### **"Test runs too fast"**

**Solution:**
```bash
# Slow motion mode
npx playwright test --headed --slow-mo=2000
```

---

## 🎉 **SUMMARY**

**You have 3 ways to see visual proof:**

1. **🌟 Playwright UI Mode** - `npm run test:ui`
   - Best experience
   - See everything live
   - Time-travel debugging

2. **🖥️ Headed Mode** - `npm run test:headed`
   - See browser open
   - Watch automation
   - Real-time execution

3. **📹 Recorded Videos** - `npm run test:report`
   - Auto-recorded on failure
   - High quality .webm
   - Screenshots included
   - Trace files for replay

**All tests automatically capture:**
- ✅ Video recording
- ✅ Screenshots
- ✅ Trace files
- ✅ Console logs
- ✅ Network activity

**You have COMPLETE visual evidence of every bug!**

---

**🎬 START WATCHING NOW:**

```bash
npm run test:ui
```

**The browser will open, tests will run, and you'll SEE everything! 🚀**
