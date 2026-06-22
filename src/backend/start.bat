@echo off
REM Nexora Production - Quick Start Script (Windows)

echo 🚀 Starting Nexora Production Backend...

REM Check if .env exists
if not exist "..\\.env" (
    echo ❌ Error: .env file not found!
    echo 📝 Copy .env.example to .env and configure:
    echo    copy ..\.env.example ..\.env
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies if needed
if not exist "venv\.installed" (
    echo 📦 Installing dependencies...
    pip install -r requirements.txt
    type nul > venv\.installed
)

REM Check if Docker services are running
echo 🐳 Checking Docker services...
docker ps | findstr nexora_postgres >nul 2>&1
if errorlevel 1 (
    echo ❌ PostgreSQL not running. Starting Docker Compose...
    cd ..
    docker-compose up -d
    cd backend
    echo ⏳ Waiting for services to be ready (30s)...
    timeout /t 30 /nobreak
)

REM Run database migration
echo 🗄️  Checking database schema...
docker exec nexora_postgres psql -U nexora -d nexora_production -c "\dt" >nul 2>&1
if errorlevel 1 (
    echo 📊 Running database migration...
    docker exec -i nexora_postgres psql -U nexora -d nexora_production < migrations\001_multi_tenant_schema.sql
)

REM Start FastAPI
echo ✅ Starting FastAPI server...
echo 📡 API will be available at: http://localhost:8000
echo 📖 API docs: http://localhost:8000/docs
echo.

cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
