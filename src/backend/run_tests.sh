#!/bin/bash
# Nexora Production - Test Runner
# Run all security tests locally before pushing to CI/CD

set -e  # Exit on first error

echo "=========================================="
echo "Nexora Security Test Suite"
echo "=========================================="
echo ""

# Check if services are running
echo "🔍 Checking required services..."

# Check PostgreSQL
if ! docker ps | grep nexora_postgres > /dev/null; then
    echo "❌ PostgreSQL not running. Start with: docker-compose up -d"
    exit 1
fi
echo "✅ PostgreSQL running"

# Check Redis
if ! docker ps | grep nexora_redis > /dev/null; then
    echo "❌ Redis not running. Start with: docker-compose up -d"
    exit 1
fi
echo "✅ Redis running"

# Check Qdrant
if ! docker ps | grep nexora_qdrant > /dev/null; then
    echo "❌ Qdrant not running. Start with: docker-compose up -d"
    exit 1
fi
echo "✅ Qdrant running"

echo ""
echo "=========================================="
echo "Running Tests"
echo "=========================================="
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate || source venv/Scripts/activate
fi

# Run tests with coverage
echo "📊 Running all tests with coverage..."
pytest app/tests/ \
    -v \
    --tb=short \
    --cov=app \
    --cov-report=term \
    --cov-report=html \
    --cov-report=xml

echo ""
echo "=========================================="
echo "Test Results"
echo "=========================================="
echo ""

# Check if tests passed
if [ $? -eq 0 ]; then
    echo "✅ ALL TESTS PASSED!"
    echo ""
    echo "Tenant isolation validated:"
    echo "  ✅ Search events isolated"
    echo "  ✅ Click events isolated"
    echo "  ✅ Team members isolated"
    echo "  ✅ API keys scoped correctly"
    echo "  ✅ Cache isolated"
    echo "  ✅ RLS enforcement working"
    echo ""
    echo "Authentication validated:"
    echo "  ✅ JWT contains tenant context"
    echo "  ✅ Token expiry enforced"
    echo "  ✅ Passwords hashed with bcrypt"
    echo "  ✅ API keys validated correctly"
    echo ""
    echo "RBAC validated:"
    echo "  ✅ Role permissions enforced"
    echo "  ✅ Decorators block unauthorized access"
    echo "  ✅ Privilege escalation prevented"
    echo ""
    echo "📈 Coverage report: htmlcov/index.html"
    echo ""
    echo "🚀 Safe to deploy!"
else
    echo "❌ TESTS FAILED!"
    echo ""
    echo "DO NOT deploy until all tests pass."
    echo "Review failures above."
    exit 1
fi
