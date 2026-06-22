@echo off
REM Nexora Production - Test Runner (Windows)

echo ==========================================
echo Nexora Security Test Suite
echo ==========================================
echo.

REM Check if services are running
echo Checking required services...

docker ps | findstr nexora_postgres >nul 2>&1
if errorlevel 1 (
    echo PostgreSQL not running. Start with: docker-compose up -d
    exit /b 1
)
echo PostgreSQL running

docker ps | findstr nexora_redis >nul 2>&1
if errorlevel 1 (
    echo Redis not running. Start with: docker-compose up -d
    exit /b 1
)
echo Redis running

docker ps | findstr nexora_qdrant >nul 2>&1
if errorlevel 1 (
    echo Qdrant not running. Start with: docker-compose up -d
    exit /b 1
)
echo Qdrant running

echo.
echo ==========================================
echo Running Tests
echo ==========================================
echo.

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
)

REM Run tests with coverage
echo Running all tests with coverage...
pytest app\tests\ -v --tb=short --cov=app --cov-report=term --cov-report=html --cov-report=xml

if errorlevel 1 (
    echo.
    echo ==========================================
    echo TESTS FAILED!
    echo ==========================================
    echo.
    echo DO NOT deploy until all tests pass.
    echo Review failures above.
    exit /b 1
) else (
    echo.
    echo ==========================================
    echo ALL TESTS PASSED!
    echo ==========================================
    echo.
    echo Tenant isolation validated
    echo Authentication validated
    echo RBAC validated
    echo.
    echo Coverage report: htmlcov\index.html
    echo.
    echo Safe to deploy!
)
