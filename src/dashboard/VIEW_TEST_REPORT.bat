@echo off
echo ========================================
echo   NEXORA - TEST REPORT VIEWER
echo   View Videos, Screenshots, Results
echo ========================================
echo.
echo Opening interactive HTML report...
echo.
echo You'll see:
echo  - All test results
echo  - Failed tests highlighted
echo  - Click any test to see:
echo    * Video recording
echo    * Screenshots
echo    * Error details
echo    * Trace viewer
echo.
echo Loading report...
echo.

cd /d "%~dp0"
call npm run test:report

pause
