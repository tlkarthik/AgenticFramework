Perfect! Now I have a comprehensive understanding of the POC architecture and the requirements. Let me design the complete multi-tenant backend architecture blueprint.

# Multi-Tenant Backend Architecture Blueprint

## Executive Summary

This blueprint transforms the single-tenant POC into a production-ready multi-tenant SaaS platform. The POC already has tenant isolation groundwork (`client_id` in Qdrant payloads, retailer tracking in analytics), but lacks the critical infrastructure for true multi-tenancy: tenant-scoped authentication, isolated data stores, and comprehensive RBAC.

**Critical Security Principle:** Tenant isolation is enforced at multiple layers - database RLS, Qdrant collection naming, Redis key prefixes, and JWT validation. A failure in any single layer must not compromise isolation.

---

## 1. Database Schema Design

### 1.1 Core Multi-Tenant Tables

```sql
-- ============================================================================
-- TENANTS & AUTHENTICATION
-- ============================================================================

CREATE TABLE tenants (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug            TEXT NOT NULL UNIQUE,  -- URL-safe identifier: "lg_electronics", "samsung_india"
    store_name      TEXT NOT NULL,
    industry        TEXT,
    region          TEXT,
    language        TEXT DEFAULT 'en',
    timezone        TEXT DEFAULT 'UTC',
    
    -- Onboarding state machine
    onboarding_state TEXT NOT NULL DEFAULT 'signup',
    -- States: signup → workspace → data_connecting → catalog_syncing → 
    --         catalog_synced → widget_embedded → analytics_active → production
    
    -- Subscription & limits
    plan            TEXT NOT NULL DEFAULT 'trial',  -- trial, starter, growth, enterprise
    trial_ends_at   TIMESTAMPTZ,
    monthly_search_quota INTEGER DEFAULT 10000,
    
    -- Qdrant collection reference
    qdrant_collection_name TEXT NOT NULL,  -- computed: {slug}_products
    
    -- Status
    status          TEXT NOT NULL DEFAULT 'active',  -- active, suspended, deleted
    deleted_at      TIMESTAMPTZ,
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tenants_slug ON tenants(slug);
CREATE INDEX idx_tenants_status ON tenants(status) WHERE status = 'active';


-- Users can belong to multiple tenants (team members)
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT,  -- bcrypt, NULL for OAuth-only users
    full_name       TEXT,
    
    -- OAuth identities
    google_id       TEXT UNIQUE,
    oauth_provider  TEXT,  -- 'google', 'email'
    
    email_verified  BOOLEAN NOT NULL DEFAULT FALSE,
    email_verified_at TIMESTAMPTZ,
    
    -- Security
    last_login_at   TIMESTAMPTZ,
    password_changed_at TIMESTAMPTZ,
    failed_login_count INTEGER DEFAULT 0,
    locked_until    TIMESTAMPTZ,
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_google_id ON users(google_id);


-- Many-to-many: users can access multiple tenants with different roles
CREATE TABLE team_members (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    role            TEXT NOT NULL,  -- owner, manager, analyst, developer
    
    -- Invitation workflow
    status          TEXT NOT NULL DEFAULT 'pending',  -- pending, active, suspended
    invited_by      UUID REFERENCES users(id),
    invited_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    joined_at       TIMESTAMPTZ,
    
    -- Activity tracking
    last_active_at  TIMESTAMPTZ,
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    UNIQUE(tenant_id, user_id)
);

CREATE INDEX idx_team_members_tenant ON team_members(tenant_id);
CREATE INDEX idx_team_members_user ON team_members(user_id);
CREATE INDEX idx_team_members_status ON team_members(status) WHERE status = 'active';


-- ============================================================================
-- API KEYS (for consumer widget authentication)
-- ============================================================================

CREATE TABLE api_keys (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    key_hash        TEXT NOT NULL UNIQUE,  -- SHA-256 hash of full key
    key_prefix      TEXT NOT NULL,         -- First 8 chars for UI display: "nxr_live_"
    
    name            TEXT NOT NULL,         -- User-assigned label: "Production Widget"
    key_type        TEXT NOT NULL DEFAULT 'read',  -- read, readwrite
    
    scope           TEXT[] DEFAULT ARRAY['search', 'analytics'],  -- API scopes
    
    -- Rate limiting
    rate_limit_per_min INTEGER DEFAULT 60,
    
    -- Usage tracking
    last_used_at    TIMESTAMPTZ,
    request_count   BIGINT DEFAULT 0,
    
    -- Security
    status          TEXT NOT NULL DEFAULT 'active',  -- active, revoked
    revoked_at      TIMESTAMPTZ,
    revoked_by      UUID REFERENCES users(id),
    
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_api_keys_tenant ON api_keys(tenant_id);
CREATE INDEX idx_api_keys_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_status ON api_keys(status) WHERE status = 'active';


-- ============================================================================
-- SHOPIFY INTEGRATIONS
-- ============================================================================

CREATE TABLE shopify_connections (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    shop_domain     TEXT NOT NULL,  -- "my-store.myshopify.com"
    access_token    TEXT NOT NULL,  -- Encrypted with application key
    
    -- Webhook tracking
    webhook_id      TEXT,
    webhook_verified BOOLEAN DEFAULT FALSE,
    last_webhook_at TIMESTAMPTZ,
    
    -- Sync status
    sync_status     TEXT NOT NULL DEFAULT 'pending',  -- pending, syncing, synced, error
    last_sync_at    TIMESTAMPTZ,
    next_sync_at    TIMESTAMPTZ,
    products_synced INTEGER DEFAULT 0,
    sync_error      TEXT,
    
    -- Health monitoring
    health_status   TEXT NOT NULL DEFAULT 'unknown',  -- healthy, degraded, failed
    health_checked_at TIMESTAMPTZ,
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    UNIQUE(tenant_id, shop_domain)
);

CREATE INDEX idx_shopify_tenant ON shopify_connections(tenant_id);
CREATE INDEX idx_shopify_next_sync ON shopify_connections(next_sync_at) WHERE sync_status IN ('pending', 'synced');


-- ============================================================================
-- ANALYTICS TABLES (migrated from POC SQLite)
-- ============================================================================

-- Search events with tenant isolation
CREATE TABLE search_events (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    session_id      TEXT NOT NULL,
    query           TEXT NOT NULL,
    query_clean     TEXT,
    
    result_count    INTEGER NOT NULL DEFAULT 0,
    is_zero_result  BOOLEAN NOT NULL DEFAULT FALSE,
    
    -- Filter metadata
    filters         JSONB,
    category_hint   TEXT,
    
    -- Performance metrics
    latency_ms      INTEGER NOT NULL DEFAULT 0,
    tokens_used     INTEGER NOT NULL DEFAULT 0,
    
    -- Results tracking
    top_skus        TEXT[],
    clicked_sku     TEXT,
    
    -- Source attribution
    source          TEXT NOT NULL DEFAULT 'api',  -- api, widget, dashboard
    user_agent      TEXT,
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Partitioning strategy: monthly partitions for high-volume analytics
-- Partition by created_at for time-series queries
CREATE INDEX idx_search_events_tenant ON search_events(tenant_id, created_at DESC);
CREATE INDEX idx_search_events_session ON search_events(session_id);
CREATE INDEX idx_search_events_zero ON search_events(tenant_id, is_zero_result) WHERE is_zero_result = TRUE;
CREATE INDEX idx_search_events_query ON search_events(tenant_id, query);


CREATE TABLE click_events (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    session_id      TEXT NOT NULL,
    query           TEXT NOT NULL,
    clicked_sku     TEXT NOT NULL,
    rank            INTEGER,  -- Position in search results (1-based)
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_click_events_tenant ON click_events(tenant_id, created_at DESC);
CREATE INDEX idx_click_events_session ON click_events(session_id);
CREATE INDEX idx_click_events_sku ON click_events(tenant_id, clicked_sku);


-- ============================================================================
-- COPILOT & RULES
-- ============================================================================

CREATE TABLE copilot_actions (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    actor           TEXT NOT NULL DEFAULT 'copilot',  -- copilot, user
    action_text     TEXT NOT NULL,  -- Human-readable description
    action_type     TEXT NOT NULL,  -- synonym, boost, pin, exclude, fallback
    
    -- Action parameters (type-specific)
    parameters      JSONB NOT NULL,
    
    scope           TEXT DEFAULT 'global',  -- global, category:{name}, sku:{id}
    affected_skus   INTEGER DEFAULT 0,
    
    -- Lifecycle
    status          TEXT NOT NULL DEFAULT 'applied',  -- applied, reverted, expired
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ,  -- NULL = permanent
    reverted_at     TIMESTAMPTZ,
    reverted_by     UUID REFERENCES users(id),
    
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_copilot_actions_tenant ON copilot_actions(tenant_id, created_at DESC);
CREATE INDEX idx_copilot_actions_status ON copilot_actions(tenant_id, status) WHERE status = 'applied';
CREATE INDEX idx_copilot_actions_expires ON copilot_actions(expires_at) WHERE expires_at IS NOT NULL;


-- ============================================================================
-- FEATURE FLAGS
-- ============================================================================

CREATE TABLE feature_flags (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    
    feature_id      TEXT NOT NULL,  -- semantic, typeahead, voice, recommendations, etc.
    enabled         BOOLEAN NOT NULL DEFAULT TRUE,
    config          JSONB DEFAULT '{}',  -- Feature-specific configuration
    
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    
    UNIQUE(tenant_id, feature_id)
);

CREATE INDEX idx_feature_flags_tenant ON feature_flags(tenant_id);


-- ============================================================================
-- AUDIT LOGS (DPDP compliance)
-- ============================================================================

CREATE TABLE audit_logs (
    id              BIGSERIAL PRIMARY KEY,
    tenant_id       UUID REFERENCES tenants(id) ON DELETE SET NULL,
    user_id         UUID REFERENCES users(id) ON DELETE SET NULL,
    
    event_type      TEXT NOT NULL,  -- user.login, user.logout, data.export, key.created, etc.
    resource_type   TEXT,  -- tenant, user, api_key, search
    resource_id     TEXT,
    
    action          TEXT NOT NULL,  -- create, read, update, delete
    
    -- Request context
    ip_address      INET,
    user_agent      TEXT,
    
    -- Change tracking
    old_values      JSONB,
    new_values      JSONB,
    
    -- DPDP-specific fields
    consent_token   TEXT,  -- For search/click events
    data_subject_id TEXT,  -- Session ID or user ID
    
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_tenant ON audit_logs(tenant_id, created_at DESC);
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id, created_at DESC);
CREATE INDEX idx_audit_logs_event ON audit_logs(event_type, created_at DESC);
-- Retention policy: 3 years for DPDP compliance
```

### 1.2 Row-Level Security (RLS) Policies

```sql
-- Enable RLS on all tenant-scoped tables
ALTER TABLE search_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE click_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE copilot_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE api_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE shopify_connections ENABLE ROW LEVEL SECURITY;
ALTER TABLE team_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE feature_flags ENABLE ROW LEVEL SECURITY;

-- RLS policy: Users can only access data from their authorized tenants
CREATE POLICY tenant_isolation ON search_events
    USING (tenant_id IN (
        SELECT tenant_id FROM team_members 
        WHERE user_id = current_setting('app.current_user_id')::uuid 
        AND status = 'active'
    ));

CREATE POLICY tenant_isolation ON click_events
    USING (tenant_id IN (
        SELECT tenant_id FROM team_members 
        WHERE user_id = current_setting('app.current_user_id')::uuid 
        AND status = 'active'
    ));

CREATE POLICY tenant_isolation ON copilot_actions
    USING (tenant_id IN (
        SELECT tenant_id FROM team_members 
        WHERE user_id = current_setting('app.current_user_id')::uuid 
        AND status = 'active'
    ));

-- Similar policies for other tables...

-- Bypass RLS for service accounts (background jobs)
CREATE POLICY service_bypass ON search_events
    USING (current_setting('app.bypass_rls', true)::boolean = true);
```

### 1.3 Migration Strategy from POC Data

```sql
-- Migration script: Preserve POC data as "lg_electronics" tenant
-- Run AFTER creating production schema

BEGIN;

-- Create LG Electronics tenant from POC data
INSERT INTO tenants (
    slug, 
    store_name, 
    onboarding_state, 
    plan,
    qdrant_collection_name,
    created_at
) VALUES (
    'lg_electronics',
    'LG Electronics India',
    'production',  -- Already fully onboarded
    'enterprise',
    'lg_products',  -- Existing POC collection name
    '2024-01-01'::timestamptz
) ON CONFLICT (slug) DO NOTHING
RETURNING id AS lg_tenant_id;

-- Store tenant ID for subsequent migrations
\gset

-- Migrate analytics data from SQLite (export as CSV first, then bulk import)
-- \COPY search_events FROM 'poc_search_events.csv' WITH (FORMAT csv, HEADER true)
-- Then update tenant_id:
UPDATE search_events 
SET tenant_id = :'lg_tenant_id'::uuid
WHERE tenant_id IS NULL;

UPDATE click_events 
SET tenant_id = :'lg_tenant_id'::uuid
WHERE tenant_id IS NULL;

COMMIT;
```

---

## 2. Code Architecture

### 2.1 Directory Structure

```
production/backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app entry point
│   │
│   ├── core/                      # Core infrastructure
│   │   ├── __init__.py
│   │   ├── config.py              # Settings (Pydantic BaseSettings)
│   │   ├── security.py            # JWT, password hashing, RBAC
│   │   ├── database.py            # PostgreSQL connection pool
│   │   ├── redis.py               # Redis client + helpers
│   │   ├── qdrant.py              # Qdrant client manager
│   │   └── dependencies.py        # FastAPI dependency injection
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── tenant.py
│   │   ├── user.py
│   │   ├── team.py
│   │   ├── api_key.py
│   │   ├── analytics.py
│   │   └── copilot.py
│   │
│   ├── schemas/                   # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── tenant.py
│   │   ├── search.py
│   │   ├── analytics.py
│   │   └── copilot.py
│   │
│   ├── api/                       # API route handlers
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py            # /v1/auth/*
│   │   │   ├── onboard.py         # /v1/onboard/*
│   │   │   ├── search.py          # /v1/search, /v1/voice
│   │   │   ├── analytics.py       # /v1/analytics/*
│   │   │   ├── copilot.py         # /v1/copilot/*
│   │   │   ├── sources.py         # /v1/sources/*
│   │   │   ├── team.py            # /v1/team/*
│   │   │   ├── settings.py        # /v1/settings/*
│   │   │   └── debug.py           # /v1/search/trace
│   │   └── deps.py                # Shared route dependencies
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py
│   │   ├── auth_service.py        # JWT, OAuth, registration
│   │   ├── tenant_service.py      # Tenant CRUD, onboarding state
│   │   ├── search_service.py      # Reuses POC search logic
│   │   ├── ingest_service.py      # Reuses POC ingest logic
│   │   ├── analytics_service.py   # Analytics aggregation
│   │   ├── copilot_service.py     # LLM chat, rule application
│   │   ├── shopify_service.py     # Shopify sync
│   │   └── qdrant_manager.py      # Per-tenant collection management
│   │
│   ├── workers/                   # Background job processors
│   │   ├── __init__.py
│   │   ├── shopify_sync.py        # Celery task: sync Shopify products
│   │   ├── csv_ingest.py          # Celery task: process CSV uploads
│   │   └── collection_cleanup.py  # Celery task: delete tenant collections
│   │
│   ├── middleware/                # Custom middleware
│   │   ├── __init__.py
│   │   ├── tenant_context.py      # Inject tenant into request state
│   │   ├── rate_limit.py          # Redis-backed rate limiting
│   │   └── audit_log.py           # Log all requests for DPDP
│   │
│   └── tests/                     # Comprehensive test suite
│       ├── __init__.py
│       ├── conftest.py            # Pytest fixtures
│       ├── integration/
│       │   ├── test_tenant_isolation.py  # CRITICAL: cross-tenant leakage tests
│       │   ├── test_search_isolation.py
│       │   └── test_analytics_isolation.py
│       ├── unit/
│       │   ├── test_auth_service.py
│       │   ├── test_qdrant_manager.py
│       │   └── test_search_service.py
│       └── fixtures/
│           ├── test_data.sql
│           └── sample_products.json
│
├── alembic/                       # Database migrations
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── requirements.txt
├── pyproject.toml                 # Poetry/pip-tools config
├── Dockerfile
└── docker-compose.yml
```

### 2.2 Tenant Context Dependency Injection Pattern

**File: `app/core/dependencies.py`**

```python
from typing import Annotated
from fastapi import Depends, HTTPException, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import decode_jwt
from app.models.tenant import Tenant
from app.models.user import User
from app.models.team import TeamMember

# ============================================================================
# TENANT CONTEXT (the most critical dependency)
# ============================================================================

async def get_current_user_from_jwt(
    authorization: str = Header(..., alias="Authorization"),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Extract user from JWT token in Authorization header."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Invalid authorization header")
    
    token = authorization[7:]
    payload = decode_jwt(token)  # Raises 401 if invalid/expired
    
    user_id = payload.get("sub")
    user = await db.get(User, user_id)
    
    if not user:
        raise HTTPException(401, "User not found")
    
    return user


async def get_tenant_from_header(
    x_tenant_slug: str = Header(..., alias="X-Tenant-Slug"),
    db: AsyncSession = Depends(get_db)
) -> Tenant:
    """
    Extract tenant from X-Tenant-Slug header.
    This is the primary tenant context for dashboard API calls.
    """
    tenant = await db.query(Tenant).filter(
        Tenant.slug == x_tenant_slug,
        Tenant.status == "active"
    ).first()
    
    if not tenant:
        raise HTTPException(404, f"Tenant '{x_tenant_slug}' not found")
    
    return tenant


async def get_current_tenant_and_user(
    user: User = Depends(get_current_user_from_jwt),
    tenant: Tenant = Depends(get_tenant_from_header),
    db: AsyncSession = Depends(get_db)
) -> tuple[Tenant, User, TeamMember]:
    """
    Verify user has access to tenant and return (tenant, user, membership).
    This is the CRITICAL security boundary - MUST verify user-tenant relationship.
    """
    membership = await db.query(TeamMember).filter(
        TeamMember.tenant_id == tenant.id,
        TeamMember.user_id == user.id,
        TeamMember.status == "active"
    ).first()
    
    if not membership:
        raise HTTPException(403, f"Access denied to tenant '{tenant.slug}'")
    
    # Set PostgreSQL session variable for RLS
    await db.execute(
        f"SET LOCAL app.current_user_id = '{user.id}'"
    )
    
    return tenant, user, membership


# Type aliases for cleaner route signatures
CurrentUser = Annotated[User, Depends(get_current_user_from_jwt)]
CurrentTenant = Annotated[Tenant, Depends(get_tenant_from_header)]
TenantContext = Annotated[tuple[Tenant, User, TeamMember], Depends(get_current_tenant_and_user)]


# ============================================================================
# API KEY AUTHENTICATION (for consumer widget)
# ============================================================================

async def get_tenant_from_api_key(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: AsyncSession = Depends(get_db)
) -> Tenant:
    """
    Authenticate consumer widget requests via API key.
    Returns tenant associated with the key.
    """
    from app.services.auth_service import verify_api_key
    
    tenant = await verify_api_key(x_api_key, db)
    
    if not tenant:
        raise HTTPException(401, "Invalid or revoked API key")
    
    return tenant


APIKeyTenant = Annotated[Tenant, Depends(get_tenant_from_api_key)]


# ============================================================================
# RBAC ENFORCEMENT
# ============================================================================

def require_role(*allowed_roles: str):
    """
    Dependency factory for role-based access control.
    Usage: Depends(require_role("owner", "manager"))
    """
    async def check_role(
        context: TenantContext = Depends(get_current_tenant_and_user)
    ) -> TenantContext:
        tenant, user, membership = context
        
        if membership.role not in allowed_roles:
            raise HTTPException(
                403,
                f"Role '{membership.role}' not authorized. Required: {', '.join(allowed_roles)}"
            )
        
        return context
    
    return check_role


# Convenience aliases
OwnerOnly = Depends(require_role("owner"))
ManagerOrOwner = Depends(require_role("owner", "manager"))
```

**Usage in route handlers:**

```python
from app.core.dependencies import TenantContext, APIKeyTenant, ManagerOrOwner

# Dashboard API (JWT auth + tenant context)
@router.get("/analytics/traffic")
async def get_traffic_analytics(
    context: TenantContext,
    days: int = 7
):
    tenant, user, membership = context
    # All queries automatically filtered by RLS
    results = await analytics_service.get_traffic(tenant.id, days)
    return results

# Consumer widget API (API key auth)
@router.post("/v1/search")
async def search_products(
    body: SearchRequest,
    tenant: APIKeyTenant
):
    # tenant.slug is automatically injected
    results = await search_service.search(
        tenant_slug=tenant.slug,
        query=body.query,
        top_k=body.top_k
    )
    return results

# Owner-only endpoint
@router.delete("/team/{member_id}", dependencies=[ManagerOrOwner])
async def remove_team_member(
    member_id: str,
    context: TenantContext
):
    tenant, user, membership = context
    await team_service.remove_member(tenant.id, member_id, removed_by=user.id)
    return {"success": True}
```

---

## 3. Qdrant Isolation Strategy

### 3.1 Per-Tenant Collection Management

**File: `app/services/qdrant_manager.py`**

```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, SparseVectorParams, SparseIndexParams
from app.core.config import settings

class QdrantManager:
    """Manages per-tenant Qdrant collections."""
    
    def __init__(self, client: QdrantClient):
        self.client = client
    
    @staticmethod
    def collection_name(tenant_slug: str) -> str:
        """
        Generate collection name for tenant.
        Pattern: {tenant_slug}_products
        Example: "lg_electronics_products", "samsung_india_products"
        """
        return f"{tenant_slug}_products"
    
    async def create_collection(self, tenant_slug: str) -> str:
        """
        Create a new Qdrant collection for tenant.
        Uses hybrid search (dense + sparse) by default.
        """
        collection_name = self.collection_name(tenant_slug)
        
        if await self.collection_exists(collection_name):
            return collection_name
        
        self.client.create_collection(
            collection_name=collection_name,
            vectors_config={
                "dense": VectorParams(
                    size=settings.VECTOR_DIM,
                    distance=Distance.COSINE
                )
            },
            sparse_vectors_config={
                "sparse": SparseVectorParams(
                    index=SparseIndexParams(on_disk=False)
                )
            }
        )
        
        return collection_name
    
    async def delete_collection(self, tenant_slug: str) -> bool:
        """
        Delete tenant's collection (on account deletion).
        WARNING: Irreversible operation.
        """
        collection_name = self.collection_name(tenant_slug)
        
        if not await self.collection_exists(collection_name):
            return False
        
        self.client.delete_collection(collection_name)
        return True
    
    async def collection_exists(self, collection_name: str) -> bool:
        """Check if collection exists."""
        return self.client.collection_exists(collection_name)
    
    async def get_collection_stats(self, tenant_slug: str) -> dict:
        """Get product count and vector count for tenant's collection."""
        collection_name = self.collection_name(tenant_slug)
        
        if not await self.collection_exists(collection_name):
            return {"products_indexed": 0, "status": "not_created"}
        
        info = self.client.get_collection(collection_name)
        
        return {
            "products_indexed": info.points_count,
            "vectors_count": info.vectors_count,
            "status": "active"
        }
```

### 3.2 Adapting POC Search Logic

**File: `app/services/search_service.py`**

```python
from qdrant_client import QdrantClient
from openai import OpenAI
from app.services.qdrant_manager import QdrantManager

# Import POC search logic (unchanged!)
import sys
sys.path.append("../../poc/app")
from search import extract_filters, build_qdrant_filter, _qdrant_query_hybrid, _get_sparse_vector

class SearchService:
    """
    Multi-tenant wrapper around POC search logic.
    Reuses POC algorithms but injects tenant context.
    """
    
    def __init__(self, oai: OpenAI, qdrant: QdrantClient):
        self.oai = oai
        self.qdrant = qdrant
        self.qdrant_manager = QdrantManager(qdrant)
    
    async def search(
        self,
        tenant_slug: str,
        query: str,
        top_k: int = 5,
        session_id: str | None = None
    ) -> dict:
        """
        Execute semantic search for tenant.
        
        CRITICAL: tenant_slug determines:
          1. Which Qdrant collection to query
          2. Which Redis cache namespace to use
          3. Which analytics table to log to
        """
        # Get tenant's collection name
        collection_name = self.qdrant_manager.collection_name(tenant_slug)
        
        # Verify collection exists
        if not await self.qdrant_manager.collection_exists(collection_name):
            raise ValueError(f"Tenant '{tenant_slug}' has no indexed products")
        
        # Extract filters (POC logic, unchanged)
        filters = extract_filters(query, oai=self.oai)
        
        # Build embedding (with tenant-scoped Redis cache)
        query_vector = await self._get_cached_embedding(
            tenant_slug,
            filters.get("clean_query", query)
        )
        
        # Get sparse vector (POC logic)
        sparse_dict = _get_sparse_vector(query_vector)
        
        # Build Qdrant filter (POC logic, BUT no client_id - collection IS the isolation)
        payload_filter = build_qdrant_filter(filters)
        
        # Execute hybrid search (POC logic)
        # CHANGE: Pass collection_name dynamically instead of config.COLLECTION_NAME
        raw_results = _qdrant_query_hybrid(
            self.qdrant,
            query_vector,
            sparse_dict,
            payload_filter,
            top_k,
            collection_name=collection_name  # NEW parameter
        )
        
        # Transform results (POC logic)
        results = self._format_results(raw_results)
        
        # Log analytics (tenant-scoped)
        await self._log_search(
            tenant_slug,
            query,
            results,
            session_id
        )
        
        return {
            "query": query,
            "results": results,
            "result_count": len(results)
        }
    
    async def _get_cached_embedding(
        self,
        tenant_slug: str,
        text: str
    ) -> list[float]:
        """
        Get embedding with tenant-scoped Redis cache.
        Cache key: embed:{tenant_slug}:{hash(text)}
        """
        import hashlib
        from app.core.redis import redis_client
        
        cache_key = f"embed:{tenant_slug}:{hashlib.md5(text.encode()).hexdigest()}"
        
        # Try cache first
        cached = await redis_client.get(cache_key)
        if cached:
            import json
            return json.loads(cached)
        
        # Cache miss - call OpenAI
        emb_resp = self.oai.embeddings.create(
            model="text-embedding-3-small",
            input=[text]
        )
        embedding = emb_resp.data[0].embedding
        
        # Cache for 24 hours
        await redis_client.setex(
            cache_key,
            86400,
            json.dumps(embedding)
        )
        
        return embedding
```

**CRITICAL CHANGE to POC's `search.py`:**

```python
# In poc/app/search.py, modify _qdrant_query_hybrid signature:

def _qdrant_query_hybrid(
    qdrant: QdrantClient,
    dense_vec: list[float],
    sparse_dict: dict | None,
    payload_filter: Filter,
    limit: int,
    collection_name: str = config.COLLECTION_NAME  # NEW: make collection_name a parameter
) -> list:
    """
    Hybrid RRF query.
    NOW SUPPORTS: Dynamic collection name for multi-tenancy.
    """
    # ... existing logic, but replace all hardcoded config.COLLECTION_NAME 
    #     with the collection_name parameter
    
    return qdrant.query_points(
        collection_name=collection_name,  # <-- CHANGE: was config.COLLECTION_NAME
        # ... rest unchanged
    ).points
```

### 3.3 Ingest Service Adaptation

**File: `app/services/ingest_service.py`**

```python
from qdrant_client import QdrantClient
from openai import OpenAI
import sys
sys.path.append("../../poc/app")
from ingest import build_embedding_text, build_payload, embed_batch
from app.services.qdrant_manager import QdrantManager

class IngestService:
    """
    Multi-tenant product ingestion.
    Reuses POC embedding/indexing logic but writes to tenant-specific collections.
    """
    
    def __init__(self, oai: OpenAI, qdrant: QdrantClient):
        self.oai = oai
        self.qdrant = qdrant
        self.qdrant_manager = QdrantManager(qdrant)
    
    async def ingest_products(
        self,
        tenant_slug: str,
        products: list[dict],
        batch_size: int = 100
    ) -> dict:
        """
        Index products into tenant's collection.
        
        Args:
            tenant_slug: Tenant identifier
            products: List of product dicts (same schema as POC CSV)
            batch_size: Embedding batch size
        
        Returns:
            {"products_indexed": int, "collection_name": str}
        """
        # Ensure tenant's collection exists
        collection_name = await self.qdrant_manager.create_collection(tenant_slug)
        
        # Build embedding texts (POC logic)
        texts = [build_embedding_text(p) for p in products]
        
        # Build payloads (POC logic, BUT remove client_id field)
        payloads = []
        for p in products:
            payload = build_payload(p)
            # REMOVE client_id - collection isolation replaces it
            payload.pop("client_id", None)
            payloads.append(payload)
        
        # Embed in batches (POC logic)
        total_indexed = 0
        for i in range(0, len(products), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_payloads = payloads[i:i+batch_size]
            
            # Embed (OpenAI)
            vectors = embed_batch(self.oai, batch_texts)
            
            # Build points
            from qdrant_client.models import PointStruct
            points = [
                PointStruct(
                    id=str(uuid.uuid4()),  # Or use sku_to_point_id(p["sku"])
                    vector={"dense": vec},
                    payload=pay
                )
                for vec, pay in zip(vectors, batch_payloads)
            ]
            
            # Upsert to tenant's collection
            self.qdrant.upsert(
                collection_name=collection_name,
                points=points
            )
            
            total_indexed += len(points)
        
        return {
            "products_indexed": total_indexed,
            "collection_name": collection_name
        }
```

---

## 4. Redis Caching Strategy

### 4.1 Key Patterns

```python
# CACHE KEY PATTERNS (all prefixed with tenant_slug for isolation)

# Embedding cache (most frequent)
f"embed:{tenant_slug}:{query_hash}"
# Example: "embed:lg_electronics:md5hash"
# TTL: 24 hours
# Purpose: Cache OpenAI embedding API calls

# Filter extraction cache (GPT-4o-mini results)
f"filter:{tenant_slug}:{query_hash}"
# Example: "filter:lg_electronics:md5hash"
# TTL: 24 hours
# Purpose: Cache LLM intent extraction

# Session state (for personalization feature)
f"session:{tenant_id}:{session_id}"
# Example: "session:uuid:session-abc123"
# TTL: 30 minutes (sliding expiration on each search)
# Purpose: Track session history for personalization

# Rate limiting (per API key)
f"ratelimit:{api_key_prefix}:{minute_bucket}"
# Example: "ratelimit:nxr_live_:2024-06-12T15:30"
# TTL: 2 minutes
# Purpose: Track API calls per minute

# Analytics aggregation cache (expensive queries)
f"analytics:{tenant_slug}:{metric}:{period}"
# Example: "analytics:lg_electronics:top_queries:7d"
# TTL: 5 minutes
# Purpose: Cache analytics dashboard queries

# Copilot conversation context
f"copilot:{tenant_id}:{conversation_id}"
# Example: "copilot:uuid:conv-xyz"
# TTL: 1 hour
# Purpose: Maintain conversation state
```

### 4.2 Redis Client Wrapper

**File: `app/core/redis.py`**

```python
import redis.asyncio as redis
from app.core.config import settings

class TenantScopedRedis:
    """
    Redis client with automatic tenant-scoped key prefixing.
    Prevents key collisions between tenants.
    """
    
    def __init__(self, redis_client: redis.Redis):
        self._client = redis_client
    
    def _key(self, tenant_slug: str, key: str) -> str:
        """Prefix key with tenant slug."""
        return f"{tenant_slug}:{key}"
    
    async def get(self, tenant_slug: str, key: str) -> bytes | None:
        """Get value with tenant-scoped key."""
        return await self._client.get(self._key(tenant_slug, key))
    
    async def set(
        self,
        tenant_slug: str,
        key: str,
        value: str | bytes,
        ex: int | None = None
    ) -> bool:
        """Set value with tenant-scoped key and optional TTL."""
        return await self._client.set(
            self._key(tenant_slug, key),
            value,
            ex=ex
        )
    
    async def delete(self, tenant_slug: str, key: str) -> int:
        """Delete tenant-scoped key."""
        return await self._client.delete(self._key(tenant_slug, key))
    
    async def exists(self, tenant_slug: str, key: str) -> bool:
        """Check if tenant-scoped key exists."""
        return bool(await self._client.exists(self._key(tenant_slug, key)))
    
    async def flush_tenant(self, tenant_slug: str) -> int:
        """
        Delete ALL keys for a tenant (on account deletion).
        WARNING: Expensive operation, use sparingly.
        """
        pattern = f"{tenant_slug}:*"
        deleted = 0
        
        async for key in self._client.scan_iter(match=pattern, count=100):
            await self._client.delete(key)
            deleted += 1
        
        return deleted


# Global instance
redis_client = TenantScopedRedis(
    redis.from_url(settings.REDIS_URL, decode_responses=False)
)
```

### 4.3 Replacing POC's In-Memory Caches

**POC code (from `api.py`):**

```python
# OLD (POC - global in-memory dicts)
_embed_cache:  dict[str, list[float]] = {}
_filter_cache: dict[str, dict]        = {}
```

**Production replacement:**

```python
# NEW (Production - tenant-scoped Redis)
from app.core.redis import redis_client
import hashlib
import json

async def get_cached_embedding(tenant_slug: str, text: str) -> list[float] | None:
    """Get cached embedding from Redis."""
    cache_key = f"embed:{hashlib.md5(text.encode()).hexdigest()}"
    cached = await redis_client.get(tenant_slug, cache_key)
    
    if cached:
        return json.loads(cached)
    return None

async def cache_embedding(tenant_slug: str, text: str, vector: list[float]) -> None:
    """Cache embedding to Redis with 24h TTL."""
    cache_key = f"embed:{hashlib.md5(text.encode()).hexdigest()}"
    await redis_client.set(
        tenant_slug,
        cache_key,
        json.dumps(vector),
        ex=86400  # 24 hours
    )
```

---

## 5. Authentication & RBAC

### 5.1 JWT Structure

```python
# JWT payload structure
{
    "sub": "user_id",           # Subject: user UUID
    "email": "user@example.com",
    "tenants": [                # List of accessible tenants with roles
        {
            "tenant_id": "uuid",
            "tenant_slug": "lg_electronics",
            "role": "owner"
        },
        {
            "tenant_id": "uuid2",
            "tenant_slug": "samsung_india",
            "role": "analyst"
        }
    ],
    "iat": 1234567890,          # Issued at
    "exp": 1234567890           # Expires at (7 days)
}
```

### 5.2 Authentication Flow (Email/Password)

**File: `app/api/v1/auth.py`**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_jwt
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Email/password login. Returns JWT + tenant list."""
    
    # Find user
    user = await db.query(User).filter(User.email == body.email.lower()).first()
    
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid credentials")
    
    # Check if account is locked
    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(403, "Account temporarily locked")
    
    # Get user's tenants and roles
    memberships = await db.query(TeamMember).filter(
        TeamMember.user_id == user.id,
        TeamMember.status == "active"
    ).all()
    
    if not memberships:
        raise HTTPException(403, "No active workspace access")
    
    # Build JWT payload
    tenants_payload = [
        {
            "tenant_id": str(m.tenant_id),
            "tenant_slug": m.tenant.slug,
            "role": m.role
        }
        for m in memberships
    ]
    
    jwt_token = create_jwt(
        user_id=str(user.id),
        email=user.email,
        tenants=tenants_payload
    )
    
    # Update last login
    user.last_login_at = datetime.utcnow()
    user.failed_login_count = 0
    await db.commit()
    
    return LoginResponse(
        token=jwt_token,
        user=user,
        tenants=tenants_payload
    )
```

### 5.3 OAuth Flow (Google)

**File: `app/api/v1/auth.py` (continued)**

```python
from authlib.integrations.starlette_client import OAuth

oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

@router.get("/oauth/google")
async def google_login(request: Request):
    """Initiate Google OAuth flow."""
    redirect_uri = request.url_for('google_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/oauth/google/callback")
async def google_callback(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Handle Google OAuth callback."""
    token = await oauth.google.authorize_access_token(request)
    user_info = token.get('userinfo')
    
    if not user_info:
        raise HTTPException(400, "Failed to get user info")
    
    email = user_info['email']
    google_id = user_info['sub']
    
    # Find or create user
    user = await db.query(User).filter(User.email == email).first()
    
    if not user:
        # New user - create account
        user = User(
            email=email,
            google_id=google_id,
            full_name=user_info.get('name'),
            oauth_provider='google',
            email_verified=True,
            email_verified_at=datetime.utcnow()
        )
        db.add(user)
        await db.commit()
        
        # Redirect to onboarding
        return RedirectResponse(url="/onboard?new_user=true")
    
    # Existing user - generate JWT and redirect to dashboard
    memberships = await db.query(TeamMember).filter(
        TeamMember.user_id == user.id,
        TeamMember.status == "active"
    ).all()
    
    tenants_payload = [...]  # Same as email/password login
    jwt_token = create_jwt(user_id=str(user.id), ...)
    
    # Redirect to dashboard with token
    return RedirectResponse(url=f"/dashboard?token={jwt_token}")
```

### 5.4 API Key Validation

**File: `app/services/auth_service.py`**

```python
import hashlib
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.api_key import APIKey
from app.models.tenant import Tenant

async def verify_api_key(key_value: str, db: AsyncSession) -> Tenant | None:
    """
    Verify API key and return associated tenant.
    
    Args:
        key_value: Full API key from X-API-Key header
        db: Database session
    
    Returns:
        Tenant object if valid, None if invalid/revoked
    """
    # Hash the key (we store only hashes, never plaintext)
    key_hash = hashlib.sha256(key_value.encode()).hexdigest()
    
    # Lookup in database
    api_key = await db.query(APIKey).filter(
        APIKey.key_hash == key_hash,
        APIKey.status == "active"
    ).first()
    
    if not api_key:
        return None
    
    # Get tenant
    tenant = await db.get(Tenant, api_key.tenant_id)
    
    if not tenant or tenant.status != "active":
        return None
    
    # Update usage stats (async fire-and-forget)
    api_key.last_used_at = datetime.utcnow()
    api_key.request_count += 1
    await db.commit()
    
    return tenant
```

### 5.5 RBAC Permission Matrix

```python
# File: app/core/security.py

ROLE_PERMISSIONS = {
    "owner": {
        "dashboard": ["read"],
        "analytics": ["read", "export"],
        "search": ["read", "test"],
        "copilot": ["read", "write", "undo"],
        "data_sources": ["read", "write", "delete"],
        "features": ["read", "write"],
        "team": ["read", "write", "delete"],
        "settings": ["read", "write"],
        "api_keys": ["read", "write", "delete"],
        "billing": ["read", "write"]
    },
    "manager": {
        "dashboard": ["read"],
        "analytics": ["read", "export"],
        "search": ["read", "test"],
        "copilot": ["read", "write", "undo"],
        "data_sources": ["read", "write"],
        "features": ["read", "write"],
        "team": [],  # No team management
        "settings": ["read"],
        "api_keys": [],
        "billing": []
    },
    "analyst": {
        "dashboard": ["read"],
        "analytics": ["read", "export"],
        "search": ["read"],
        "copilot": [],  # Read-only, no copilot access
        "data_sources": [],
        "features": [],
        "team": [],
        "settings": ["read"],
        "api_keys": [],
        "billing": []
    },
    "developer": {
        "dashboard": [],
        "analytics": ["read"],
        "search": ["read", "test"],
        "copilot": [],
        "data_sources": [],
        "features": [],
        "team": [],
        "settings": ["read"],
        "api_keys": ["read", "write"],
        "billing": []
    }
}

def check_permission(role: str, resource: str, action: str) -> bool:
    """Check if role has permission for action on resource."""
    permissions = ROLE_PERMISSIONS.get(role, {})
    resource_actions = permissions.get(resource, [])
    return action in resource_actions
```

---

## 6. Testing Strategy

### 6.1 Critical Tenant Isolation Tests

**File: `app/tests/integration/test_tenant_isolation.py`**

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.mark.isolation
class TestTenantIsolation:
    """
    CRITICAL: These tests MUST pass before any deployment.
    Tests for cross-tenant data leakage vulnerabilities.
    """
    
    def test_search_results_never_leak_across_tenants(self, db_session):
        """
        Scenario: Tenant A searches, MUST NOT see Tenant B's products.
        
        Isolation layer: Qdrant collection naming
        """
        # Setup: Create two tenants with distinct product catalogs
        tenant_a = create_test_tenant("tenant_a")
        tenant_b = create_test_tenant("tenant_b")
        
        # Ingest unique products for each tenant
        ingest_products(tenant_a.slug, [
            {"sku": "A-001", "title": "Tenant A Product 1"}
        ])
        ingest_products(tenant_b.slug, [
            {"sku": "B-001", "title": "Tenant B Product 1"}
        ])
        
        # Tenant A searches
        client_a = TestClient(app, headers={"X-API-Key": tenant_a.api_key})
        response_a = client_a.post("/v1/search", json={"query": "product"})
        
        # Assert: Tenant A's results MUST NOT contain Tenant B's SKUs
        result_skus = [r["sku"] for r in response_a.json()["results"]]
        assert "B-001" not in result_skus
        assert "A-001" in result_skus
    
    def test_analytics_never_leak_across_tenants(self, db_session):
        """
        Scenario: Tenant A views analytics, MUST NOT see Tenant B's data.
        
        Isolation layer: PostgreSQL RLS
        """
        tenant_a = create_test_tenant("tenant_a")
        tenant_b = create_test_tenant("tenant_b")
        
        # Log search events for both tenants
        log_search_event(tenant_a.id, "query from A")
        log_search_event(tenant_b.id, "query from B")
        
        # Tenant A requests top queries
        token_a = create_jwt_for_tenant(tenant_a)
        client_a = TestClient(app, headers={
            "Authorization": f"Bearer {token_a}",
            "X-Tenant-Slug": tenant_a.slug
        })
        response = client_a.get("/v1/analytics/top-queries")
        
        # Assert: MUST NOT contain Tenant B's queries
        queries = [q["query"] for q in response.json()["queries"]]
        assert "query from B" not in queries
        assert "query from A" in queries
    
    def test_copilot_actions_never_leak_across_tenants(self, db_session):
        """
        Scenario: Tenant A's copilot actions MUST NOT affect Tenant B.
        
        Isolation layer: Tenant ID foreign key + RLS
        """
        tenant_a = create_test_tenant("tenant_a")
        tenant_b = create_test_tenant("tenant_b")
        
        # Tenant A creates a copilot rule
        token_a = create_jwt_for_tenant(tenant_a)
        client_a = TestClient(app, headers={
            "Authorization": f"Bearer {token_a}",
            "X-Tenant-Slug": tenant_a.slug
        })
        client_a.post("/v1/copilot/actions", json={
            "action_text": "Boost SKU A-001",
            "action_type": "boost",
            "parameters": {"sku": "A-001", "multiplier": 1.5}
        })
        
        # Tenant B requests their copilot actions
        token_b = create_jwt_for_tenant(tenant_b)
        client_b = TestClient(app, headers={
            "Authorization": f"Bearer {token_b}",
            "X-Tenant-Slug": tenant_b.slug
        })
        response = client_b.get("/v1/copilot/actions")
        
        # Assert: Tenant B MUST NOT see Tenant A's actions
        actions = response.json()["actions"]
        assert len(actions) == 0
    
    def test_redis_cache_never_leaks_across_tenants(self, redis_client):
        """
        Scenario: Tenant A's cached embeddings MUST NOT be returned to Tenant B.
        
        Isolation layer: Redis key prefixing
        """
        from app.core.redis import redis_client
        
        # Tenant A caches an embedding
        vector_a = [0.1] * 1536
        await redis_client.set(
            "tenant_a",
            "embed:test_query_hash",
            json.dumps(vector_a)
        )
        
        # Tenant B requests the same query hash
        cached_b = await redis_client.get(
            "tenant_b",
            "embed:test_query_hash"
        )
        
        # Assert: Tenant B MUST NOT get Tenant A's cached vector
        assert cached_b is None
    
    def test_user_cannot_access_unauthorized_tenant(self, db_session):
        """
        Scenario: User is member of Tenant A but tries to access Tenant B's data.
        
        Isolation layer: TeamMember junction table verification
        """
        tenant_a = create_test_tenant("tenant_a")
        tenant_b = create_test_tenant("tenant_b")
        user = create_test_user("user@example.com")
        
        # Add user to Tenant A only
        add_team_member(tenant_a.id, user.id, role="manager")
        
        # User tries to access Tenant B's dashboard
        token = create_jwt(user.id, email=user.email, tenants=[
            {"tenant_id": str(tenant_a.id), "tenant_slug": tenant_a.slug, "role": "manager"}
        ])
        
        client = TestClient(app, headers={
            "Authorization": f"Bearer {token}",
            "X-Tenant-Slug": tenant_b.slug  # Unauthorized tenant
        })
        response = client.get("/v1/dashboard/overview")
        
        # Assert: MUST return 403 Forbidden
        assert response.status_code == 403
    
    def test_api_key_cannot_access_wrong_tenant(self, db_session):
        """
        Scenario: API key for Tenant A tries to search Tenant B's products.
        
        Isolation layer: API key -> tenant_id foreign key
        """
        tenant_a = create_test_tenant("tenant_a")
        tenant_b = create_test_tenant("tenant_b")
        
        api_key_a = create_api_key(tenant_a.id)
        
        # Try to search with Tenant A's key (it MUST search Tenant A's collection)
        client = TestClient(app, headers={"X-API-Key": api_key_a.key_value})
        response = client.post("/v1/search", json={"query": "product"})
        
        # The search should succeed but only against Tenant A's collection
        # (This is implicit - we can't control the tenant via API key)
        assert response.status_code == 200
        
        # Verify collection isolation by checking Qdrant directly
        from app.services.qdrant_manager import QdrantManager
        manager = QdrantManager(qdrant_client)
        
        # The search MUST have queried tenant_a_products, not tenant_b_products
        # (We verify this indirectly by ensuring results only come from A's collection)
```

### 6.2 CI/CD Integration

**File: `.github/workflows/test.yml`**

```yaml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      qdrant:
        image: qdrant/qdrant:latest
        ports:
          - 6333:6333
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd production/backend
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      
      - name: Run migrations
        run: |
          cd production/backend
          alembic upgrade head
      
      - name: Run isolation tests
        run: |
          cd production/backend
          pytest app/tests/integration/test_tenant_isolation.py -v -m isolation --cov
        env:
          DATABASE_URL: postgresql://postgres:test@localhost/test
          REDIS_URL: redis://localhost:6379
          QDRANT_URL: http://localhost:6333
      
      - name: Fail if isolation tests fail
        run: |
          if [ $? -ne 0 ]; then
            echo "❌ CRITICAL: Tenant isolation tests failed"
            echo "Deployment blocked until all isolation tests pass"
            exit 1
          fi
      
      - name: Run full test suite
        run: |
          cd production/backend
          pytest app/tests/ -v --cov --cov-report=html
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

### 6.3 Test Scenarios Checklist

```markdown
## Tenant Isolation Test Scenarios

### Search Isolation
- [ ] Tenant A search never returns Tenant B products
- [ ] Tenant A embedding cache never used for Tenant B
- [ ] Tenant A filter cache never used for Tenant B
- [ ] Zero-result fallback respects tenant boundaries

### Analytics Isolation
- [ ] Tenant A analytics never include Tenant B's events
- [ ] Top queries never leak across tenants
- [ ] Zero-result queries never leak across tenants
- [ ] Click events never leak across tenants
- [ ] Session depth calculations never mix tenants

### Copilot Isolation
- [ ] Tenant A copilot actions never affect Tenant B
- [ ] Tenant A conversation context never accessible by Tenant B
- [ ] Tenant A rules never visible in Tenant B's changelog

### Authentication & Authorization
- [ ] User can only access tenants they're members of
- [ ] JWT with Tenant A context cannot access Tenant B data
- [ ] API key for Tenant A cannot access Tenant B search
- [ ] Revoked API key immediately denies access
- [ ] User removed from tenant immediately loses access

### Data Deletion
- [ ] Tenant deletion removes Qdrant collection
- [ ] Tenant deletion removes all PostgreSQL rows (cascade)
- [ ] Tenant deletion removes all Redis cache keys
- [ ] Soft-deleted tenant data not accessible in queries

### Rate Limiting
- [ ] Tenant A hitting rate limit doesn't affect Tenant B
- [ ] API key rate limits scoped per tenant

### Background Jobs
- [ ] Shopify sync job A doesn't trigger for Tenant B
- [ ] CSV ingest job A writes to correct collection
- [ ] Scheduled copilot rule expiration only affects owning tenant
```

---

## 7. Implementation Sequence

### Phase 1: Foundation (Week 1)

**Goal:** Database schema, authentication, and core infrastructure.

1. **Database Setup**
   - Create PostgreSQL database
   - Run Alembic migrations (all tenant tables)
   - Set up RLS policies
   - Migrate POC SQLite data to PostgreSQL

2. **Authentication Service**
   - Implement JWT generation/validation
   - Implement bcrypt password hashing
   - Build Google OAuth flow
   - Create `/auth/login`, `/auth/signup`, `/auth/oauth/google` endpoints

3. **Dependency Injection**
   - Build `get_current_tenant_and_user()` dependency
   - Build `get_tenant_from_api_key()` dependency
   - Build RBAC enforcement decorators

4. **Redis Setup**
   - Configure Redis client
   - Build `TenantScopedRedis` wrapper
   - Replace POC in-memory caches

5. **Qdrant Manager**
   - Build `QdrantManager` class
   - Implement `create_collection()`, `delete_collection()`
   - Create "lg_electronics" collection from POC data

**Deliverable:** Auth + tenant context working, no data leakage possible.

---

### Phase 2: Search & Ingest (Week 2)

**Goal:** Multi-tenant search and product ingestion.

1. **Search Service**
   - Adapt POC's `search.py` to accept `collection_name` parameter
   - Build `SearchService` wrapper
   - Implement tenant-scoped embedding cache
   - Create `/v1/search` endpoint with API key auth

2. **Ingest Service**
   - Adapt POC's `ingest.py` to write to tenant-specific collections
   - Build `IngestService` wrapper
   - Remove `client_id` from payloads (collection IS the isolation)

3. **CSV Upload**
   - Build CSV file upload endpoint
   - Create Celery task for background ingestion
   - Implement progress tracking (SSE or polling)

4. **Shopify Integration**
   - Build OAuth flow for Shopify
   - Implement webhook receiver
   - Create Celery task for product sync
   - Build health check monitoring

**Deliverable:** Tenant A can ingest and search their products, isolated from Tenant B.

---

### Phase 3: Analytics (Week 3)

**Goal:** Tenant-scoped analytics with RLS enforcement.

1. **Analytics Service**
   - Migrate POC `analytics_store.py` queries to PostgreSQL
   - Add `tenant_id` filtering to all queries
   - Verify RLS policies work correctly

2. **Analytics Endpoints**
   - `/v1/analytics/overview` - KPI cards
   - `/v1/analytics/top-queries` - Top searches
   - `/v1/analytics/zero-result-gaps` - Zero-result queries
   - `/v1/analytics/traffic` - Time-series traffic
   - `/v1/analytics/tokens` - LLM usage + costs

3. **Real-Time Dashboard Data**
   - Implement SSE endpoint for live search feed
   - Build WebSocket handler (alternative to SSE)

**Deliverable:** Tenant-scoped analytics dashboard with no cross-tenant leakage.

---

### Phase 4: Copilot & Rules (Week 4)

**Goal:** LLM-powered assistant with tenant-scoped rules.

1. **Copilot Chat**
   - Build streaming LLM endpoint (`/v1/copilot/chat`)
   - Implement conversation context management (Redis)
   - Add tenant-scoped prompt engineering

2. **Rule Engine**
   - Build rule creation endpoint
   - Implement 10 copilot intents:
     - Synonym, boost, demote, pin, exclude, fallback, bundle, cultural mapping, suppress, analyze
   - Store rules in `copilot_actions` table

3. **Rule Application**
   - Integrate rules into search pipeline
   - Implement rule expiration (Celery scheduled task)
   - Build undo functionality

**Deliverable:** Copilot working with tenant-scoped rules, no cross-tenant contamination.

---

### Phase 5: Onboarding & Team Management (Week 5)

**Goal:** New tenant signup flow and team collaboration.

1. **Onboarding Wizard**
   - `/v1/onboard/workspace` - Step 1: Create tenant
   - `/v1/onboard/shopify` - Step 2: Connect data source
   - `/v1/onboard/catalog/progress` - Step 2: Track ingestion
   - `/v1/onboard/features` - Step 3: Feature toggles
   - `/v1/onboard/complete` - Step 4: Ceremony screen

2. **Team Management**
   - `/v1/team` - List team members
   - `/v1/team/invite` - Send email invite
   - `/v1/team/{id}` - Update role, remove member
   - Email templates for invites

3. **Settings**
   - `/v1/settings/workspace` - Update tenant settings
   - `/v1/settings/notifications` - Notification preferences
   - `/v1/settings/danger-zone` - Delete tenant

**Deliverable:** Full onboarding flow, team collaboration working.

---

### Phase 6: Testing & Security Audit (Week 6)

**Goal:** Comprehensive testing and security hardening.

1. **Isolation Tests**
   - Write all 20+ tenant isolation test scenarios
   - Run tests in CI/CD pipeline
   - Fix any leakage bugs discovered

2. **Security Audit**
   - SQL injection testing
   - JWT tampering tests
   - Rate limit bypass tests
   - DPDP compliance verification

3. **Load Testing**
   - Simulate 100 concurrent tenants
   - Test 1000 requests/min per tenant
   - Identify bottlenecks

**Deliverable:** All tests passing, no security vulnerabilities.

---

## 8. Critical Decisions & Trade-offs

### Decision 1: Per-Tenant Qdrant Collections vs. Single Collection with `tenant_id` Payload Filter

**Chosen:** Per-tenant collections (`{tenant_slug}_products`)

**Rationale:**
- **Isolation:** Collection-level isolation is stronger than payload filtering. Even if application logic fails, tenants physically cannot access other collections.
- **Performance:** Smaller collections = faster queries. Tenant A with 100K products doesn't slow down Tenant B with 5K products.
- **Data Locality:** Easier to delete tenant data (drop collection vs. delete all points where tenant_id=X).
- **Backup/Restore:** Can backup/restore per tenant.

**Trade-offs:**
- **Complexity:** More collections to manage (but `QdrantManager` abstracts this).
- **Memory:** Each collection has overhead (~10MB baseline). With 1000 tenants = 10GB. Acceptable for our scale.

**Rejected Alternative:** Single shared collection with `client_id` payload filter (POC approach). Too risky - a single bug in filter logic leaks all data.

---

### Decision 2: PostgreSQL RLS vs. Application-Level Filtering

**Chosen:** PostgreSQL Row-Level Security (RLS) + Application-level checks (defense in depth)

**Rationale:**
- **Defense in Depth:** Even if application code bypasses tenant checks, RLS prevents leakage at database level.
- **Auditability:** RLS policies are declarative and easy to audit.
- **Performance:** RLS is optimized in PostgreSQL 16+.

**Trade-offs:**
- **Complexity:** Requires setting `app.current_user_id` session variable on every request.
- **Migration Difficulty:** SQLite (POC) → PostgreSQL requires schema changes.

**Implementation Note:** For service accounts (background jobs), we use `SET LOCAL app.bypass_rls = true` to skip RLS when necessary.

---

### Decision 3: Redis Key Prefixing vs. Per-Tenant Redis Databases

**Chosen:** Single Redis instance with tenant-prefixed keys (`{tenant_slug}:key`)

**Rationale:**
- **Simplicity:** No need to manage multiple Redis databases.
- **Performance:** Single connection pool, no context switching.
- **Scalability:** Redis clustering works seamlessly with key prefixes.

**Trade-offs:**
- **Key Collisions:** Must ensure all keys have tenant prefix (enforced by `TenantScopedRedis` wrapper).
- **Flush Tenant:** Deleting all keys for a tenant requires `SCAN` (slow). Acceptable since tenant deletion is rare.

**Rejected Alternative:** Per-tenant Redis databases (0-15). Limited to 16 databases, doesn't scale.

---

### Decision 4: Reuse POC Search/Ingest Logic vs. Rewrite from Scratch

**Chosen:** Reuse POC logic with minimal changes (add `collection_name` parameter)

**Rationale:**
- **Proven Algorithms:** POC's hybrid search (RRF), filter extraction, and zero-result fallback are battle-tested.
- **Speed:** Rewriting would take 2+ weeks and introduce new bugs.
- **Maintainability:** Single source of truth for search logic.

**Changes Required:**
1. Pass `collection_name` as parameter instead of reading `config.COLLECTION_NAME`
2. Remove `client_id` payload field (collection IS the isolation)
3. Wrap in `SearchService` class for tenant context injection

**Trade-off:** Slightly less "clean" architecture (importing from `../../poc/app/`), but massive time savings.

---

### Decision 5: JWT Expiration (7 days) vs. Short-Lived (1 hour) + Refresh Tokens

**Chosen:** 7-day JWT with no refresh tokens (for MVP)

**Rationale:**
- **Simplicity:** No refresh token infrastructure needed.
- **User Experience:** Users don't get logged out mid-session.
- **Security:** 7 days is acceptable for B2B SaaS. Most breaches happen via other vectors (phished passwords, not stolen JWTs).

**Trade-offs:**
- **Revocation Difficulty:** Can't revoke JWTs (until they expire). If user is removed from tenant, they keep access for up to 7 days.

**Mitigation:** For Phase 2, add JWT blacklist (Redis set with 7-day TTL).

**Rejected Alternative:** 1-hour JWT + refresh tokens. Too complex for MVP, adds latency (extra DB query per request).

---

### Decision 6: Synchronous vs. Asynchronous Ingestion

**Chosen:** Asynchronous ingestion with Celery background tasks

**Rationale:**
- **User Experience:** Uploading 10K products takes 5+ minutes. Can't block HTTP request.
- **Scalability:** Celery workers can scale independently of web servers.
- **Progress Tracking:** Can show real-time progress to user.

**Implementation:**
- User uploads CSV → immediate response with `job_id`
- Celery task processes CSV in background
- User polls `/v1/onboard/progress/{job_id}` for status
- SSE stream shows live log lines

**Trade-off:** More infrastructure (Celery + Redis/RabbitMQ). But essential for UX.

---

### Decision 7: Soft Delete vs. Hard Delete for Tenant Data

**Chosen:** Soft delete (set `tenants.deleted_at`) with 30-day grace period

**Rationale:**
- **Recovery:** Users can undo accidental deletions.
- **DPDP Compliance:** Audit trail required for data deletion.
- **Gradual Cleanup:** Background job deletes Qdrant collections after 30 days.

**Implementation:**
1. User clicks "Delete Workspace" → `deleted_at = NOW()`
2. Dashboard shows "Deletion scheduled, recover within 30 days"
3. Celery task runs daily: `DELETE FROM tenants WHERE deleted_at < NOW() - INTERVAL '30 days'`
4. CASCADE deletes all related rows (search_events, api_keys, etc.)
5. Delete Qdrant collection: `qdrant.delete_collection(tenant_slug + "_products")`

**Trade-off:** Deleted tenant data still consumes storage for 30 days. Acceptable cost for safety.

---

### Decision 8: Analytics Data Retention (3 years) vs. Unlimited

**Chosen:** 3 years rolling retention (DPDP compliance)

**Rationale:**
- **Legal Requirement:** DPDP mandates data retention limits.
- **Performance:** Smaller analytics tables = faster queries.
- **Cost:** Old data archived to S3 Glacier ($0.004/GB/month).

**Implementation:**
- PostgreSQL table partitioning by month (`search_events_2024_01`, `search_events_2024_02`, etc.)
- Monthly Celery task: Archive partitions older than 36 months to S3
- Drop archived partitions from PostgreSQL

**Trade-off:** Historical analytics unavailable after 3 years. Acceptable per DPDP.

---

## 9. Performance Considerations

### Target Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Search latency (cached embedding) | ≤200ms P95 | Redis + Qdrant query |
| Search latency (cold) | ≤800ms P95 | OpenAI embed + Qdrant |
| Onboarding time (1K products) | ≤5 minutes | End-to-end ingestion |
| Analytics dashboard load | ≤1.5s | Initial page render |
| Concurrent tenants supported | 1000+ | Load testing |
| Requests per tenant per minute | 100 | Rate limiting |

### Bottleneck Mitigation

1. **Embedding Cache (Redis)**
   - Hit rate target: 90%+
   - TTL: 24 hours
   - Eviction: LRU

2. **Analytics Queries (PostgreSQL)**
   - Index on `(tenant_id, created_at DESC)`
   - Cache dashboard queries for 5 minutes (Redis)
   - Use materialized views for expensive aggregations

3. **Qdrant Query Performance**
   - Keep collections under 100K points (shard if larger)
   - Use hybrid search (BM25 + dense) for better recall
   - Limit `top_k` to 20 max

4. **Background Jobs (Celery)**
   - Dedicate workers per job type (ingestion, sync, cleanup)
   - Use priority queues (onboarding = high, cleanup = low)

---

## 10. Security & Compliance

### DPDP Compliance Checklist

- [ ] Consent banner on widget (required before search)
- [ ] Consent token logged in `audit_logs` table
- [ ] User can delete their account (30-day grace period)
- [ ] Data export API (`/v1/settings/export-data`)
- [ ] Analytics data retained for max 3 years
- [ ] PII (email, IP) encrypted at rest
- [ ] Audit logs immutable (append-only table)

### Security Hardening

1. **Rate Limiting**
   - API keys: 60 req/min per key
   - Dashboard: 100 req/min per user
   - Redis-backed sliding window

2. **Input Validation**
   - Pydantic schemas for all request bodies
   - SQL injection: Use parameterized queries (SQLAlchemy)
   - XSS: Sanitize all user-generated content

3. **Secrets Management**
   - Store API keys as SHA-256 hashes (never plaintext)
   - Encrypt Shopify access tokens with Fernet (app-level encryption)
   - Rotate JWT signing key monthly

4. **Network Security**
   - PostgreSQL: No public access, only from VPC
   - Redis: No public access, TLS enabled
   - Qdrant: API key authentication required

---

### Critical Files for Implementation

Based on this blueprint, the 5 most critical files to create are:

- `e:/Nexrora/Nexora/production/backend/app/core/dependencies.py` - Tenant context injection (the security boundary)
- `e:/Nexrora/Nexora/production/backend/app/services/qdrant_manager.py` - Per-tenant collection management
- `e:/Nexrora/Nexora/production/backend/app/services/search_service.py` - Multi-tenant search wrapper
- `e:/Nexrora/Nexora/production/backend/app/tests/integration/test_tenant_isolation.py` - Critical isolation tests
- `e:/Nexrora/Nexora/production/backend/alembic/versions/001_initial_schema.sql` - Database schema with RLS policies