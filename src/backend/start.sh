#!/bin/bash
# Nexora Production - Quick Start Script

echo "🚀 Starting Nexora Production Backend..."

# Check if .env exists
if [ ! -f "../.env" ]; then
    echo "❌ Error: .env file not found!"
    echo "📝 Copy .env.example to .env and configure:"
    echo "   cp ../.env.example ../.env"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate || source venv/Scripts/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Check if Docker services are running
echo "🐳 Checking Docker services..."
docker ps | grep nexora_postgres > /dev/null
if [ $? -ne 0 ]; then
    echo "❌ PostgreSQL not running. Starting Docker Compose..."
    cd ..
    docker-compose up -d
    cd backend
    echo "⏳ Waiting for services to be ready (30s)..."
    sleep 30
fi

# Run database migration
echo "🗄️  Checking database schema..."
docker exec nexora_postgres psql -U nexora -d nexora_production -c "\dt" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "📊 Running database migration..."
    docker exec -i nexora_postgres psql -U nexora -d nexora_production < migrations/001_multi_tenant_schema.sql
fi

# Start FastAPI
echo "✅ Starting FastAPI server..."
echo "📡 API will be available at: http://localhost:8000"
echo "📖 API docs: http://localhost:8000/docs"
echo ""

cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
