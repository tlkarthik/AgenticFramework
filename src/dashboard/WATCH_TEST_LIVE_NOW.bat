@echo off
echo ========================================
echo   WATCH TEST RUN LIVE - RIGHT NOW!
echo   Browser will open in 3 seconds...
echo ========================================
echo.
echo You will see:
echo  1. Chrome browser opens (VISIBLE!)
echo  2. Navigates to login page
echo  3. Test looks for demo button
echo  4. Test fails (button not found)
echo  5. Screenshot captured
echo  6. Video saved
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak >nul
echo.
echo Opening browser now...
echo.

cd /d "%~dp0"

REM Run ONE test with browser VISIBLE and SLOW motion
npx playwright test tests/auth.spec.ts --headed --slow-mo=1000 --grep "AUTH-001" --workers=1

echo.
echo ========================================
echo   TEST COMPLETE!
echo ========================================
echo.
echo Video saved to: test-results\
echo.
echo To view the video that was just recorded:
echo   1. Check test-results folder
echo   2. Open the newest folder
echo   3. Double-click video.webm
echo.
pause
