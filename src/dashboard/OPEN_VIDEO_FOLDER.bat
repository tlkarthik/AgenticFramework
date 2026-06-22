@echo off
echo ========================================
echo   OPENING VIDEO FOLDER
echo ========================================
echo.
echo Videos are located in:
echo e:\Nexrora\Nexora\src\dashboard\test-results\
echo.
echo Opening folder now...
echo.

cd /d "%~dp0"
explorer test-results

echo.
echo Folder opened!
echo.
echo Look for folders like:
echo   auth-Authentication-...-chromium-desktop\
echo.
echo Inside each folder you'll find:
echo   - video.webm (video recording)
echo   - test-failed-1.png (screenshot)
echo   - trace.zip (step-by-step replay)
echo.
echo Double-click video.webm to watch!
echo.
pause
