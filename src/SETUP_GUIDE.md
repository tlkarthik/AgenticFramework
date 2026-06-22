# Nexora Production - Setup Guide

**From zero to running in 10 minutes.**

## Prerequisites

- ✅ Docker Desktop installed
- ✅ Python 3.10+ installed
- ✅ OpenAI API key ready
- ✅ Git (for cloning/pulling)

## Step-by-Step Setup

### 1️⃣ Start All Services (PostgreSQL, Redis, Qdrant)

```bash
cd e:/Nexrora/Nexora/production
docker-compose up -d
```

**Wait 30 seconds for services to initialize**, then verify:

```bash
docker-compose ps
```

Expected output:
```
NAME                STATUS
nexora_postgres     Up (healthy)
nexora_redis        Up (healthy)
nexora_qdrant       Up (healthy)
```

### 2️⃣ Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your values
# REQUIRED changes:
#   - OPENAI_API_KEY=sk-...  (your OpenAI key)
#   - JWT_SECRET_KEY=<generate with: openssl rand -hex 32>
```

**Generate JWT secret:**
```bash
openssl rand -hex 32
# Copy output to JWT_SECRET_KEY in .env
```

### 3️⃣ Install Python Dependencies

```bash
cd backend
python -m venv venv

# Activate virtual environment:
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 4️⃣ Verify Database Schema

The migration runs automatically via `docker-compose.yml`.

**Verify it worked:**
```bash
docker exec nexora_postgres psql -U nexora -d nexora_production -c "\dt"
```

Expected tables:
- `tenants`
- `team_members`
- `api_keys`
- `shopify_connections`
- `copilot_actions`
- `audit_logs`
- `search_events`
- `click_events`

**Check POC tenant migration:**
```bash
docker exec nexora_postgres psql -U nexora -d nexora_production -c "SELECT slug, store_name FROM tenants;"
```

Expected:
```
     slug        |         store_name
-----------------+-----------------------------
 lg_electronics  | LG Electronics India (POC)
```

### 5️⃣ Test Services Individually

**PostgreSQL:**
```bash
docker exec nexora_postgres psql -U nexora -d nexora_production -c "SELECT 1;"
# Expected: 1
```

**Redis:**
```bash
docker exec nexora_redis redis-cli ping
# Expected: PONG
```

**Qdrant:**
```bash
curl http://localhost:6333/
# Expected: {"title":"qdrant - vector search engine","version":"..."}
```

### 6️⃣ Start Backend API (Coming Next)

```bash
# This will be available after we create main.py
cd backend/app
uvicorn main:app --reload --port 8000
```

## 🎯 What's Built So Far

### ✅ Infrastructure Layer
- Docker Compose with 3 services (PostgreSQL, Redis, Qdrant)
- Production-ready database schema with Row-Level Security
- POC data migrated to "lg_electronics" tenant

### ✅ Backend Foundation
| Component | File | Status |
|-----------|------|--------|
| Configuration | `backend/app/core/config.py` | ✅ Complete |
| Database Layer | `backend/app/core/database.py` | ✅ Complete |
| JWT Auth | `backend/app/auth/jwt_handler.py` | ✅ Complete |
| API Keys | `backend/app/auth/api_keys.py` | ✅ Complete |
| Auth Dependencies | `backend/app/auth/dependencies.py` | ✅ Complete |
| Redis Cache | `backend/app/cache/redis_client.py` | ✅ Complete |
| Database Migration | `backend/migrations/001_multi_tenant_schema.sql` | ✅ Complete |

### ⏳ Next to Build
1. FastAPI main app (`backend/app/main.py`) with tenant middleware
2. Search engine adapter (POC → multi-tenant)
3. Admin API endpoints (onboarding, copilot, analytics, team)
4. Consumer widget API endpoints (`/v1/search`, `/v1/click`)
5. Tenant isolation tests (CI/CD gate)

## 🔧 Common Issues & Fixes

### Issue: `docker-compose` command not found

**Fix:**
```bash
# Try with dash:
docker compose up -d
```

### Issue: Port 5432 already in use

**Fix:**
```bash
# Stop existing PostgreSQL
# Windows:
net stop postgresql-x64-15

# Or change port in docker-compose.yml:
ports:
  - "5433:5432"  # Use 5433 instead
```

### Issue: `openssl` command not found (Windows)

**Fix:**
```powershell
# Generate in PowerShell:
[Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Minimum 0 -Maximum 256 }))

# Or use online generator:
# https://generate-secret.vercel.app/32
```

### Issue: Database migration didn't run

**Fix:**
```bash
# Manually apply migration:
docker exec -i nexora_postgres psql -U nexora -d nexora_production < backend/migrations/001_multi_tenant_schema.sql

# Verify:
docker exec nexora_postgres psql -U nexora -d nexora_production -c "\dt"
```

## 🧪 Verify Setup is Working

Run this checklist:

```bash
# 1. Services running
docker-compose ps
# All should show "Up (healthy)"

# 2. PostgreSQL connected
docker exec nexora_postgres psql -U nexora -d nexora_production -c "SELECT COUNT(*) FROM tenants;"
# Should return: 1 (lg_electronics tenant)

# 3. Redis connected
docker exec nexora_redis redis-cli ping
# Should return: PONG

# 4. Qdrant connected
curl http://localhost:6333/collections
# Should return: {"result":{"collections":[]}}

# 5. Environment file configured
cat .env | grep OPENAI_API_KEY
# Should show your OpenAI key (not empty)

# 6. Python dependencies installed
pip list | grep fastapi
# Should show: fastapi x.x.x
```

**All checks passed?** ✅ You're ready for the next phase!

## 📊 Tech Stack Summary

| Layer | Technology | Port | Status |
|-------|-----------|------|--------|
| **Database** | PostgreSQL 15 | 5432 | ✅ Running |
| **Cache** | Redis 7 | 6379 | ✅ Running |
| **Vector Search** | Qdrant v1.8.4 | 6333 | ✅ Running |
| **Backend** | FastAPI + Python | 8000 | ⏳ Next |
| **Dashboard** | Next.js 15 | 3000 | ⏳ Later |
| **Widget** | Preact | CDN | ⏳ Later |

## 🎓 Understanding the Architecture

### Multi-Tenant Isolation (3 Layers)

1. **PostgreSQL RLS (Row-Level Security)**
   - Every query filtered by `tenant_id`
   - Enforced at database level
   - Can't be bypassed from application code

2. **Qdrant Per-Tenant Collections**
   - Each tenant: `{slug}_products` collection
   - Physical separation
   - Example: `lg_electronics_products`, `samsung_india_products`

3. **Redis Tenant-Scoped Keys**
   - Key pattern: `{tenant_slug}:{type}:{identifier}`
   - Example: `lg_electronics:embed:oled tv 55 inch`
   - Prevents cache poisoning

### Authentication Flow

**Dashboard Users (JWT):**
```
User → Login → JWT with (tenant_id, role) → API Request → Verified
```

**Widget (API Key):**
```
Widget → X-API-Key header → Validated → Tenant resolved → Search
```

### Request Pipeline

```
1. HTTP Request
   ↓
2. Extract Auth (JWT or API key)
   ↓
3. Resolve Tenant Context
   ↓
4. Set PostgreSQL RLS context (set_tenant_context)
   ↓
5. Execute business logic
   ↓
6. All DB queries auto-filtered by tenant_id
   ↓
7. Response
```

## 🚀 What's Next?

Now that infrastructure is ready, we'll build:

1. **Phase 2A:** FastAPI main app + tenant middleware
2. **Phase 2B:** Search engine (adapt POC for multi-tenancy)
3. **Phase 2C:** Admin API endpoints (70+ endpoints from feature extraction)
4. **Phase 2D:** Tenant isolation tests (CI/CD gate)
5. **Phase 3:** Next.js dashboard (convert HTML prototype)
6. **Phase 4:** Preact widget (≤15KB with Shadow DOM)

**Current Progress:** 🟢🟢🟢⚪⚪⚪⚪⚪⚪⚪ (30% - Foundation Complete)

Ready to continue? The next step is building the FastAPI main application with tenant middleware and adapting the POC search engine.
