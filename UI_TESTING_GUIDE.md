# 🧪 UI TESTING GUIDE - Nexora Dashboard

**Date:** June 14, 2026  
**Mode:** Demo Mode (No Backend Required)

---

## 🚀 QUICK START (10 seconds)

1. Open: **http://localhost:3000/login**
2. Click: **"Enter Demo Mode"** button (big amber button)
3. You're in! Test all pages.

---

## ✅ STEP-BY-STEP TESTING

### **Step 1: Login (Demo Mode)**

**URL:** http://localhost:3000/login

**Actions:**
1. ✅ Click **"Enter Demo Mode"** button
2. ✅ Should redirect to dashboard automatically
3. ✅ No password needed!

**What to Check:**
- Amber demo mode box is visible
- Button is clickable
- Redirects to /dashboard

---

### **Step 2: Dashboard Home**

**URL:** http://localhost:3000/dashboard

**What to Check:**
- ✅ 4 KPI cards display (Searches, Sessions, CTR, Revenue)
- ✅ Numbers show: 0 or demo data
- ✅ Icons render (search, users, click, money)
- ✅ "Quick Actions" section with 3 cards
- ✅ "Getting Started" blue gradient box with 4 steps
- ✅ Logout button in top-right

**Actions:**
- Hover over cards (should highlight)
- Click logout (should work)

---

### **Step 3: Analytics Page** 🎯

**URL:** http://localhost:3000/dashboard/analytics

**What to Check:**
- ✅ "Back to Dashboard" button works
- ✅ Period selector: 3 buttons (7d, 30d, 90d)
- ✅ 4 KPI cards with green/red percentage changes
- ✅ **Traffic Chart** - Area chart with 3 colored lines
- ✅ **Top Queries Table** - 5 queries with CTR and conversion
- ✅ **Zero-Result Queries** - 3 queries with "Fix with Copilot" button
- ✅ **Conversion Funnel** - 3 horizontal bars (teal, blue, amber)
- ✅ Blue insight box at bottom

**Actions to Test:**
1. Click period buttons → Chart should stay (data is static for demo)
2. Scroll down to see all sections
3. Check if recharts loaded properly (no errors)

**Expected:**
- No blank charts
- All data displays
- Colors are vibrant (teal, blue, amber)

---

### **Step 4: Onboarding Wizard** 🎯

**URL:** http://localhost:3000/onboarding/workspace

**What to Check:**

**Progress Bar:**
- ✅ 4 circles at top (1-2-3-4)
- ✅ Current step highlighted in teal
- ✅ Lines between steps

**Step 1: Workspace**
- ✅ Form with 4 fields (Store Name, Industry, Region, Language)
- ✅ Dropdowns work
- ✅ Continue button at bottom
- ✅ Security icon with "Your data is encrypted"

**Actions:**
1. Fill store name: "Test Store"
2. Select industry: "Electronics"
3. Select region: "India (Mumbai)"
4. Select language: "English"
5. Click **Continue**

**Step 2: Connect Data**
**URL:** http://localhost:3000/onboarding/connect

- ✅ 2 main cards: Shopify (green) and CSV (blue)
- ✅ 2 disabled cards: REST API, Google Merchant (grayed out)
- ✅ Blue info box with CSV format requirements
- ✅ Click CSV → Choose file button appears

**Actions:**
1. Click Shopify card → Alert appears (OAuth not implemented)
2. Click CSV card → File input becomes active
3. Upload any CSV → Progress bar animates 0-100%
4. Click **Continue**

**Step 3: Features**
**URL:** http://localhost:3000/onboarding/features

- ✅ 8 feature cards in 2x4 grid
- ✅ Each has icon, name, description
- ✅ Toggle switches on each card
- ✅ Tier badges (Free/Pro/Enterprise)
- ✅ Summary box shows enabled count

**Actions:**
1. Click toggle switches → Card backgrounds change color
2. Click entire card → Toggle switches
3. Count updates in summary box
4. Click **Continue**

**Step 4: Complete**
**URL:** http://localhost:3000/onboarding/complete

- ✅ Animated checkmark (bouncing)
- ✅ Health score circle with 91/100
- ✅ Score animates from 0 to 91
- ✅ 4 green "What's Working" boxes
- ✅ Blue "Next Steps" box with 4 numbered steps
- ✅ Big gradient button: "Open Dashboard"

**Actions:**
1. Watch score animation (should count up)
2. Click **Open Dashboard** → Redirects to /dashboard

---

### **Step 5: Team Management** 🎯

**URL:** http://localhost:3000/dashboard/team

**What to Check:**
- ✅ "Invite Member" button (top-right, teal)
- ✅ Team members table with 3 rows
- ✅ Status badges (Active/Pending)
- ✅ Role badges (Owner/Manager/Analyst)
- ✅ 4 role description cards at bottom
- ✅ Each card has permissions list with checkmarks/crosses

**Actions to Test:**
1. Click **Invite Member** button
   - ✅ Modal opens
   - ✅ Email input field
   - ✅ Role dropdown
   - ✅ Cancel and Send Invite buttons

2. Fill form:
   - Email: test@example.com
   - Role: Manager
   - Click **Send Invite**
   - ✅ Modal closes (may show alert)

3. Click **Remove** button on any member (not Owner)

**Expected:**
- Table displays properly
- Badges are colored correctly
- Modal animations smooth

---

### **Step 6: Settings** 🎯

**URL:** http://localhost:3000/dashboard/settings

**What to Check:**

**API Keys Section:**
- ✅ "Create New Key" button (top-right)
- ✅ 2 demo keys displayed
- ✅ Each key shows: name, prefix, scopes, dates

**Actions:**
1. Click **Create New Key**
   - ✅ Modal opens
   - ✅ Key Name input field
   - ✅ Submit → Shows full API key
   - ✅ Copy button appears

2. Click **Copy API Key** → Clipboard alert

**Widget Embed Code:**
- ✅ Black code block with green text
- ✅ HTML code snippet visible
- ✅ **Copy Embed Code** button
- ✅ Blue info box with installation steps (4 items)

**Actions:**
1. Click **Copy Embed Code** → Alert shows

**Workspace Settings:**
- ✅ 3 form fields (Store Name, Industry, Region)
- ✅ Dropdowns work
- ✅ Save Changes button (teal)

**Danger Zone:**
- ✅ Red border box at bottom
- ✅ "Delete Workspace" button (red)

---

### **Step 7: Copilot Chat** 🎯

**URL:** http://localhost:3000/dashboard/copilot

**What to Check:**

**Chat Area (Left Side):**
- ✅ Welcome message from AI Copilot
- ✅ AI avatar (teal circle with robot icon)
- ✅ Timestamp on each message

**Suggested Prompts:**
- ✅ 3 gray pill buttons at bottom
- ✅ Clicking fills input field

**Input Area:**
- ✅ Text input field
- ✅ Send button (paper plane icon)
- ✅ Disabled when empty

**Sidebar (Right Side):**
- ✅ "Active Adjustments" heading
- ✅ 2 demo adjustments with badges
- ✅ Quick actions section with 3 buttons

**Actions to Test:**
1. Click suggested prompt → Fills input
2. Click **Send** → User message appears (right side, teal)
3. Wait 1.5 seconds → AI response appears (left side, gray)
4. Typing animation shows (3 bouncing dots)

**Test Messages:**
- Type: "boost OLED TV"
- Type: "show trending products"
- Type: "add synonym fridge → refrigerator"

**Expected:**
- AI responds intelligently
- Messages scroll automatically
- Timestamps show

---

## 🐛 KNOWN ISSUES & FIXES

### **Issue 1: Login Loop**
**Symptom:** After login, redirects back to login
**Fix:** ✅ FIXED - Use Demo Mode button

### **Issue 2: Charts Not Showing**
**Symptom:** Blank white space where charts should be
**Fix:** 
- Recharts might not be installed
- Check browser console for errors
- Reload page

### **Issue 3: Backend Not Running**
**Symptom:** API errors in console
**Fix:** ✅ NOT NEEDED - Demo mode uses fake data

---

## 📊 TESTING CHECKLIST

Copy this checklist and mark as you test:

```
AUTHENTICATION:
[ ] Demo mode button works
[ ] Redirects to dashboard
[ ] Logout works

DASHBOARD HOME:
[ ] 4 KPI cards display
[ ] Quick actions cards
[ ] Getting started guide
[ ] Responsive on mobile

ANALYTICS:
[ ] Period selector works
[ ] Traffic chart renders
[ ] Top queries table shows
[ ] Zero-result section shows
[ ] Funnel visualization displays

ONBOARDING (4 STEPS):
[ ] Progress indicator shows correctly
[ ] Step 1: Form submission works
[ ] Step 2: Data source cards clickable
[ ] Step 3: Feature toggles work
[ ] Step 4: Health score animates
[ ] Can complete full flow

TEAM:
[ ] Invite modal opens/closes
[ ] Role cards display correctly
[ ] Table shows 3 members

SETTINGS:
[ ] Create API key modal works
[ ] Copy buttons trigger alerts
[ ] Embed code displays
[ ] Workspace form editable

COPILOT:
[ ] Welcome message shows
[ ] Can send messages
[ ] AI responds with delay
[ ] Suggested prompts work
[ ] Active adjustments sidebar

NAVIGATION:
[ ] Back buttons work
[ ] URLs are correct
[ ] No 404 errors
[ ] Logout from any page works

RESPONSIVE:
[ ] Works on desktop (1920px)
[ ] Works on tablet (768px)
[ ] Works on mobile (375px)
```

---

## 🎯 CRITICAL TESTS (Do These First)

1. **Demo Login** → Should work in 1 click
2. **Analytics Charts** → Must render without errors
3. **Onboarding Flow** → Complete all 4 steps
4. **Copilot Chat** → Send message, get response
5. **Settings Copy Buttons** → Should trigger alerts

---

## 🚨 REPORT ISSUES

If you find bugs, report with:
1. **Page URL**
2. **What you did** (steps)
3. **What happened** (error)
4. **What you expected**
5. **Screenshot** (if possible)

---

## ✅ SUCCESS CRITERIA

**All pages should:**
- Load without errors
- Display demo data
- Be clickable/interactive
- Look professional
- Be responsive
- No console errors

**If all 7 pages work:** ✅ **UI Testing PASSED**

---

## 🔗 Quick Test URLs

```bash
# Start here
http://localhost:3000/login

# Test all pages
http://localhost:3000/dashboard
http://localhost:3000/dashboard/analytics
http://localhost:3000/onboarding/workspace
http://localhost:3000/dashboard/team
http://localhost:3000/dashboard/settings
http://localhost:3000/dashboard/copilot
```

---

**Ready to test!** Start with the login page and work through each section. 🚀
