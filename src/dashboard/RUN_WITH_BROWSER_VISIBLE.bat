@echo off
echo ========================================
echo   NEXORA - WATCH BROWSER AUTOMATION
echo   See Chrome Open and Tests Run!
echo ========================================
echo.
echo This will:
echo  1. Open Chrome browser (you'll see it!)
echo  2. Navigate to login page
echo  3. Try to find demo mode button
echo  4. Show the bug (button not found)
echo  5. Take screenshot
echo  6. Save video
echo.
echo Starting in 3 seconds...
timeout /t 3 /nobreak >nul
echo.

cd /d "%~dp0"
call npm run test:headed -- tests/auth.spec.ts --grep "AUTH-001" --workers=1

echo.
echo ========================================
echo   TEST COMPLETE!
echo ========================================
echo.
echo Evidence saved in: test-results\
echo  - Video recording (video.webm)
echo  - Screenshot (test-failed-1.png)
echo.
echo To view report:
echo   npm run test:report
echo.
pause
