@echo off
echo ========================================
echo   NEXORA - VISUAL UI TESTING
echo   Watch Browser Automation Live!
echo ========================================
echo.
echo Starting Playwright UI Mode...
echo You will see:
echo  - Visual test runner interface
echo  - Click any test to run
echo  - Watch browser open automatically
echo  - See every step in real-time
echo.
echo Loading...
echo.

cd /d "%~dp0"
call npm run test:ui

pause
