# Nexora Production - Backend

Multi-tenant SaaS backend for Nexora AI-powered search platform.

## 🚀 Quick Start

### 1. Start Services (PostgreSQL, Redis, Qdrant)

```bash
cd production
docker-compose up -d
```

Verify services:
```bash
docker-compose ps

# Should show:
# nexora_postgres  - running on port 5432
# nexora_redis     - running on port 6379
# nexora_qdrant    - running on port 6333
```

### 2. Configure Environment

```bash
cd backend
cp ../.env.example .env

# Edit .env and set:
# - OPENAI_API_KEY (required)
# - JWT_SECRET_KEY (generate with: openssl rand -hex 32)
```

### 3. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 4. Run Database Migrations

```bash
# Apply schema (auto-runs via docker-compose on first start)
# Or manually:
psql -h localhost -U nexora -d nexora_production -f migrations/001_multi_tenant_schema.sql

# Verify:
psql -h localhost -U nexora -d nexora_production -c "\dt"
# Should show: tenants, team_members, api_keys, shopify_connections, etc.
```

### 5. Verify POC Migration

```bash
# Check that "lg_electronics" tenant exists:
psql -h localhost -U nexora -d nexora_production -c "SELECT slug, store_name, plan FROM tenants;"

# Expected output:
#      slug        |         store_name          |    plan
# -----------------+-----------------------------+------------
#  lg_electronics  | LG Electronics India (POC)  | enterprise
```

### 6. Start Backend API

```bash
cd backend/app
uvicorn main:app --reload --port 8000

# API docs: http://localhost:8000/docs
```

## 📁 Directory Structure

```
backend/
├── app/
│   ├── api/                 # REST endpoints
│   │   ├── v1/             # Public API (widget)
│   │   │   ├── search.py   # POST /v1/search
│   │   │   ├── voice.py    # POST /v1/voice/search
│   │   │   └── analytics.py # POST /v1/click
│   │   └── admin/          # Dashboard API
│   │       ├── auth.py     # Login, signup, OAuth
│   │       ├── onboard.py  # Onboarding flow
│   │       ├── copilot.py  # AI copilot chat
│   │       ├── team.py     # Team management
│   │       └── settings.py # Workspace settings
│   │
│   ├── auth/
│   │   ├── jwt_handler.py     ✅ JWT creation/validation
│   │   ├── api_keys.py        ✅ API key management
│   │   └── dependencies.py    ✅ FastAPI auth dependencies
│   │
│   ├── core/
│   │   ├── config.py          ✅ Settings, get_collection_name()
│   │   ├── database.py        ✅ AsyncSession, RLS enforcement
│   │   └── models.py          # SQLAlchemy models
│   │
│   ├── cache/
│   │   └── redis_client.py    ✅ Tenant-scoped Redis cache
│   │
│   ├── search/
│   │   ├── engine.py          # Adapted from POC search.py
│   │   ├── embeddings.py      # OpenAI embedding cache
│   │   └── filters.py         # Qdrant filter builder
│   │
│   ├── integrations/
│   │   ├── shopify.py         # Shopify OAuth + sync
│   │   ├── qdrant.py          # Qdrant client wrapper
│   │   └── llm.py             # LiteLLM client
│   │
│   └── tests/
│       ├── test_tenant_isolation.py  # CRITICAL: CI/CD gate
│       ├── test_auth.py
│       └── test_api.py
│
├── migrations/
│   └── 001_multi_tenant_schema.sql  ✅
│
├── scripts/
│   ├── migrate_poc.py         # Migrate POC data to production
│   └── create_tenant.py       # Manual tenant creation
│
├── requirements.txt           ✅
└── README.md                  ✅
```

## 🔑 Authentication

### JWT (Dashboard Users)

**Create token:**
```python
from app.auth.jwt_handler import create_access_token

token = create_access_token(
    tenant_id=tenant.id,
    tenant_slug="lg_electronics",
    user_id=user.id,
    role="owner",
    plan="enterprise"
)
```

**Use in requests:**
```bash
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/analytics
```

### API Keys (Widget)

**Generate key:**
```python
from app.auth.api_keys import APIKeyManager

manager = APIKeyManager(db)
full_key, prefix = await manager.generate_key(
    tenant_id=tenant.id,
    name="Production storefront",
    scope="search"
)

# full_key: nxr_live_8a7f9b2c4e1d6f3a5b8c9d0e1f2a3b4c
# Show to user ONCE, then discard. Only key_prefix stored.
```

**Use in requests:**
```bash
curl -H "X-API-Key: nxr_live_8a7f9b2c..." http://localhost:8000/v1/search
```

## 🔒 Security: Row-Level Security (RLS)

Every request MUST set tenant context before database queries:

```python
from app.core.database import set_tenant_context

@app.get("/api/analytics")
async def analytics(
    tenant: TenantContext = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db)
):
    # Set RLS context
    await set_tenant_context(db, tenant.tenant_id)
    
    # All queries now filtered by tenant_id automatically
    events = await db.execute(select(SearchEvent))
```

**RLS Enforcement:**
- ✅ Enabled on 7 tables: team_members, api_keys, shopify_connections, search_events, click_events, copilot_actions, audit_logs
- ✅ PostgreSQL RLS policies filter by `current_setting('app.current_tenant_id')`
- ✅ If `set_tenant_context()` not called → queries return 0 rows (fail-safe)

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Tenant Isolation Tests (CRITICAL)

```bash
pytest tests/test_tenant_isolation.py -v

# These MUST pass before any deployment
# - test_search_never_crosses_tenants
# - test_analytics_never_crosses_tenants
# - test_cache_never_crosses_tenants
# - test_api_keys_scoped_to_tenant
```

### Coverage Report

```bash
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
```

## 📊 Database Management

### Connect to PostgreSQL

```bash
psql -h localhost -U nexora -d nexora_production
```

### Useful Queries

```sql
-- List all tenants
SELECT slug, store_name, plan, onboarding_state FROM tenants;

-- Check tenant's search volume
SELECT COUNT(*) FROM search_events WHERE tenant_id = '<tenant_uuid>';

-- View active copilot rules
SELECT * FROM copilot_actions 
WHERE tenant_id = '<tenant_uuid>' 
AND reverted_at IS NULL 
AND (expires_at IS NULL OR expires_at > NOW());

-- Audit log for tenant
SELECT event_type, context, timestamp 
FROM audit_logs 
WHERE tenant_id = '<tenant_uuid>' 
ORDER BY timestamp DESC 
LIMIT 100;
```

### Backup Database

```bash
docker exec nexora_postgres pg_dump -U nexora nexora_production > backup_$(date +%Y%m%d).sql
```

## 🚀 Deployment

### Production Environment Variables

```bash
# Use production-grade secrets
JWT_SECRET_KEY=$(openssl rand -hex 32)
DATABASE_URL=postgresql+asyncpg://user:pass@prod-db:5432/nexora
REDIS_URL=redis://prod-redis:6379/0
QDRANT_URL=http://prod-qdrant:6333

# Disable debug features
ENABLE_RATE_LIMITING=true
ENABLE_RLS=true
```

### Run with Gunicorn (Production)

```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

## 📈 Monitoring

### Health Check

```bash
curl http://localhost:8000/health

# Expected:
# {
#   "status": "healthy",
#   "postgres": "connected",
#   "redis": "connected",
#   "qdrant": "connected",
#   "version": "1.0.0"
# }
```

### Cache Statistics

```bash
curl -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/cache/stats

# Returns:
# {
#   "embed_count": 1247,
#   "filter_count": 89,
#   "session_count": 34,
#   "total_memory_bytes": 7864320
# }
```

## 🐛 Troubleshooting

### Database Connection Failed

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check connection
psql -h localhost -U nexora -d nexora_production -c "SELECT 1;"

# Restart if needed
docker-compose restart postgres
```

### Redis Connection Failed

```bash
# Check if Redis is running
docker exec nexora_redis redis-cli ping
# Expected: PONG

# Restart if needed
docker-compose restart redis
```

### RLS Not Enforcing Isolation

```bash
# Verify RLS is enabled
psql -h localhost -U nexora -d nexora_production -c "
  SELECT tablename, rowsecurity 
  FROM pg_tables 
  WHERE schemaname = 'public';
"

# All tenant-scoped tables should show: rowsecurity = true
```

### API Key Not Working

```python
# Check if key is revoked/expired
SELECT key_prefix, revoked_at, expires_at 
FROM api_keys 
WHERE key_prefix = 'nxr_live_';

# Clear cache if key was recently created
from app.auth.api_keys import clear_api_key_cache
clear_api_key_cache()
```

## 📚 Resources

- **API Documentation:** http://localhost:8000/docs (Swagger UI)
- **Database Schema:** [migrations/001_multi_tenant_schema.sql](migrations/001_multi_tenant_schema.sql)
- **Architecture Blueprint:** [../docs/ARCHITECT_BLUEPRINT.md](../docs/ARCHITECT_BLUEPRINT.md)
- **Feature Extraction:** [../docs/COMPLETE_FEATURE_EXTRACTION.md](../docs/COMPLETE_FEATURE_EXTRACTION.md)

## ⚠️ Critical Reminders

1. **NEVER modify POC code** at `../../poc/` - It's reference only
2. **ALWAYS call `set_tenant_context()`** before database queries
3. **RUN tenant isolation tests** before every deployment
4. **NEVER commit** `.env` file with secrets
5. **ALWAYS hash API keys** with bcrypt before storing

## 🎯 Next Steps

1. ✅ Database foundation complete
2. ✅ Authentication (JWT + API keys) complete
3. ✅ Redis cache complete
4. ⏳ Build FastAPI main app with tenant middleware
5. ⏳ Adapt POC search engine for multi-tenancy
6. ⏳ Build admin API endpoints (onboarding, copilot, team)
7. ⏳ Write tenant isolation tests
8. ⏳ Build Next.js dashboard frontend
9. ⏳ Build Preact consumer widget
10. ⏳ Deploy to production
