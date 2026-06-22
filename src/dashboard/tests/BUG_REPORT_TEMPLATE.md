# 🐛 BUG REPORT

**Date:** [YYYY-MM-DD]  
**Severity:** [🔴 Critical | 🟠 High | 🟡 Medium | 🟢 Low]  
**Status:** [Open | In Progress | Fixed | Won't Fix]  
**Test ID:** [e.g., AUTH-003, DASH-015]

---

## 📋 Bug Summary

**One-line description:**  
[Brief description of the bug]

**Page/Component:**  
[e.g., /dashboard/analytics, Login page, Onboarding Step 2]

---

## 🔬 Steps to Reproduce

1. Navigate to [URL]
2. Click on [element]
3. Enter [data]
4. Observe [behavior]

---

## ❌ Expected Behavior

[What should happen]

---

## ⚠️ Actual Behavior

[What actually happens]

---

## 📸 Evidence

### Screenshot
[Attach screenshot or path to screenshot file]

### Video
[Attach video or path to video file]

### Console Errors
```
[Paste console errors here]
```

### Network Errors
```
[Paste network errors here]
```

---

## 🌐 Environment

**Browser:** [Chrome 120, Firefox 115, Safari 17]  
**OS:** [Windows 11, macOS 14, Ubuntu 22.04]  
**Viewport:** [1920x1080, 375x667 (mobile)]  
**Network:** [Online, Offline, Slow 3G]

---

## 🎯 Test Case That Failed

**Test File:** `tests/[filename].spec.ts`  
**Test Name:** `[TEST-ID]: [Test name]`  

**Test Code:**
```typescript
test('TEST-ID: Description', async ({ page }) => {
  // Paste relevant test code
});
```

---

## 🔍 Root Cause Analysis

**Suspected Cause:**  
[Your analysis of what might be causing the bug]

**Code Location:**  
[File path and line number if known]

---

## 💡 Suggested Fix

[How this could be fixed]

---

## 🏷️ Labels

- [ ] Security vulnerability
- [ ] Performance issue
- [ ] Accessibility issue
- [ ] UI/UX issue
- [ ] Data validation issue
- [ ] Network issue
- [ ] Browser compatibility issue
- [ ] Responsive design issue

---

## 🔗 Related Issues

[Link to related bugs or issues]

---

## 📝 Additional Notes

[Any other relevant information]

---

## ✅ Verification Steps (After Fix)

1. Apply the fix
2. Run test: `npm run test:[category]`
3. Manually verify on affected browsers
4. Check for regression in related features
5. Update test if needed

---

**Reported By:** [Name]  
**Assigned To:** [Name]  
**Priority:** [P0 | P1 | P2 | P3]

---

## 🔄 Status Updates

### [Date]
- **Status:** [Update]
- **Notes:** [Details]

### [Date]
- **Status:** [Update]
- **Notes:** [Details]
