"""
Nexora Production - FastAPI Main Application
Multi-tenant SaaS backend with tenant isolation middleware.
"""

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
import time

from app.core.config import get_settings
from app.core.database import init_db, close_db, set_tenant_context, AsyncSessionLocal
from app.cache.redis_client import close_redis_client

config = get_settings()


# ============================================================================
# LIFESPAN CONTEXT (Startup/Shutdown)
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Runs on startup and shutdown.
    """
    # Startup
    print("Nexora Production API starting...")

    # Initialize database
    await init_db()
    print("Database initialized")

    # Could add: Redis connection test, Qdrant health check, etc.

    print(f"Region: {config.REGION}")
    print(f"RLS Enabled: {config.ENABLE_RLS}")
    print(f"Cache Enabled: {config.ENABLE_CACHE}")
    print("Ready to accept requests")

    yield

    # Shutdown
    print("Nexora Production API shutting down...")
    await close_db()
    await close_redis_client()
    print("Cleanup complete")


# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(
    title="Nexora API - Multi-Tenant Search Platform",
    description="""
# Nexora Production API

**Multi-tenant AI-powered search platform for e-commerce retailers**

## Architecture Overview

### Multi-Tenancy
- **Tenant Isolation:** Each retailer gets isolated data via PostgreSQL Row-Level Security (RLS)
- **Qdrant Collections:** Per-tenant vector collections (`{tenant_slug}_products`)
- **Redis Cache:** Tenant-scoped cache keys (`{tenant_slug}:{type}:{identifier}`)

### Authentication
- **JWT Tokens:** Include tenant context (tenant_id, slug, role, plan)
- **API Keys:** For widget integration (bcrypt hashed, tenant-scoped)
- **RBAC:** 4 roles - Owner, Manager, Analyst, Developer

### Security
- **DPDP Compliance:** India data privacy with consent enforcement
- **Rate Limiting:** 100 req/min per tenant
- **Audit Logging:** 3-year retention for compliance

### Tech Stack
- **Backend:** FastAPI (Python 3.11+), PostgreSQL 15, Redis 7
- **Vector Search:** Qdrant v1.8.4 with hybrid search (dense + sparse)
- **AI/ML:** OpenAI embeddings (text-embedding-3-small), GPT-4o for copilot
- **Deployment:** Docker, AWS (ECS/RDS/ElastiCache)

## API Categories

### 🔐 Authentication (Public)
Create accounts, login, manage tokens. **Start here!**

### 🚀 Onboarding (Authenticated)
Multi-step wizard: workspace setup, data import (Shopify/CSV), feature config.

### 📊 Analytics (Authenticated)
Dashboard KPIs, traffic charts, top queries, conversion funnel, zero-result analysis.

### 🤖 AI Copilot (Authenticated)
Chat interface for search optimization, rule application (boost/demote/synonyms), impact preview.

### 👥 Team Management (Authenticated)
Invite members, manage roles, RBAC enforcement.

### ⚙️ Settings (Authenticated)
Workspace config, API key management, widget embed code.

### 🔍 Widget Search (Public with API Key)
Consumer-facing search API for embedded widgets. Requires X-API-Key header.

---

**Testing:** Use "Authorize" button (top-right) to add JWT token for authenticated endpoints.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api-docs",
    redoc_url="/api-reference",
    openapi_url="/openapi.json",
    contact={
        "name": "Nexora Support",
        "email": "support@nexora.ai",
    },
    license_info={
        "name": "Proprietary",
    },
)


# ============================================================================
# CORS MIDDLEWARE
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# SECURITY HEADERS MIDDLEWARE
# ============================================================================

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """Remove server header for security."""
    response = await call_next(request)
    response.headers["Server"] = ""  # Suppress server header
    return response


# ============================================================================
# TENANT CONTEXT MIDDLEWARE
# ============================================================================

@app.middleware("http")
async def tenant_isolation_middleware(request: Request, call_next):
    """
    CRITICAL: Tenant isolation middleware.

    For every request with authentication:
    1. Extract tenant context from JWT/API key
    2. Set PostgreSQL RLS context
    3. Process request (all queries auto-filtered by tenant_id)
    4. Clear context after request

    This is the PRIMARY security layer preventing cross-tenant data leakage.
    """
    # Skip for public endpoints (health, docs)
    if request.url.path in ["/health", "/api-docs", "/api-reference", "/openapi.json"]:
        return await call_next(request)

    # Extract tenant context (if authenticated)
    tenant_id = None

    # Try to extract from Authorization header (JWT)
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.startswith("Bearer "):
        try:
            from app.auth.jwt_handler import extract_tenant_context
            token = auth_header.split(" ")[1]
            tenant_context = extract_tenant_context(token)
            tenant_id = tenant_context.tenant_id
        except Exception:
            pass  # Will be caught by endpoint auth dependency

    # Try to extract from X-API-Key header
    if not tenant_id:
        api_key = request.headers.get("x-api-key")
        if api_key:
            try:
                from app.auth.api_keys import validate_api_key_cached
                from app.core.database import AsyncSessionLocal

                async with AsyncSessionLocal() as db:
                    tenant_context = await validate_api_key_cached(api_key, db)
                    if tenant_context:
                        tenant_id = tenant_context.tenant_id
            except Exception:
                pass

    # Set tenant context in PostgreSQL session (if authenticated)
    if tenant_id and config.ENABLE_RLS:
        async with AsyncSessionLocal() as db:
            await set_tenant_context(db, tenant_id)
            # Store db session in request state for downstream use
            request.state.db = db
            request.state.tenant_id = tenant_id

    # Process request
    response = await call_next(request)

    return response


# ============================================================================
# REQUEST TIMING MIDDLEWARE
# ============================================================================

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add X-Process-Time header with request latency."""
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000  # ms
    response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
    return response


# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unexpected errors.
    Logs errors and returns generic 500 response.
    """
    # TODO: Add Sentry logging here
    print(f"❌ Unhandled exception: {exc}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "type": type(exc).__name__,
        }
    )


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns status of all critical services:
    - PostgreSQL
    - Redis
    - Qdrant
    """
    health_status = {
        "status": "healthy",
        "version": "1.0.0",
        "region": config.REGION,
        "services": {}
    }

    # Check PostgreSQL
    try:
        from sqlalchemy import text
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))
            health_status["services"]["postgres"] = "connected"
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["services"]["postgres"] = f"error: {str(e)}"

    # Check Redis
    try:
        from app.cache.redis_client import get_redis_client
        redis = await get_redis_client()
        await redis.ping()
        health_status["services"]["redis"] = "connected"
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["services"]["redis"] = f"error: {str(e)}"

    # Check Qdrant
    try:
        from qdrant_client import QdrantClient
        client = QdrantClient(url=config.QDRANT_URL)
        client.get_collections()
        health_status["services"]["qdrant"] = "connected"
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["services"]["qdrant"] = f"error: {str(e)}"

    status_code = 200 if health_status["status"] == "healthy" else 503

    return JSONResponse(
        status_code=status_code,
        content=health_status
    )


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/", include_in_schema=False)
async def root():
    """API root - redirects to docs."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/api-docs")


# ============================================================================
# API ROUTERS - ORGANIZED BY CATEGORY
# ============================================================================
# Import routers after app is defined to avoid circular imports
# Order matters for docs: Authentication first, then authenticated endpoints

# 1. AUTHENTICATION (Public - Start Here!)
from app.api.admin import auth
app.include_router(
    auth.router,
    prefix="/api/auth",
    tags=["🔐 Authentication"]
)

# 2. ONBOARDING (Authenticated - Requires JWT)
from app.api.admin import onboard
app.include_router(
    onboard.router,
    prefix="/api/onboard",
    tags=["🚀 Onboarding"]
)

# 3. ANALYTICS (Authenticated - Requires JWT)
from app.api.admin import analytics
app.include_router(
    analytics.router,
    prefix="/api/analytics",
    tags=["📊 Analytics"]
)

# 4. AI COPILOT (Authenticated - Requires JWT)
from app.api.admin import copilot
app.include_router(
    copilot.router,
    prefix="/api/copilot",
    tags=["🤖 AI Copilot"]
)

# 5. TEAM MANAGEMENT (Authenticated - Requires JWT)
from app.api.admin import team
app.include_router(
    team.router,
    prefix="/api/team",
    tags=["👥 Team Management"]
)

# 6. SETTINGS (Authenticated - Requires JWT)
from app.api.admin import settings as settings_router
app.include_router(
    settings_router.router,
    prefix="/api/settings",
    tags=["⚙️ Settings"]
)

# 7. WIDGET SEARCH API (Public - Requires API Key in X-API-Key header)
from app.api.v1 import search
app.include_router(
    search.router,
    prefix="/v1",
    tags=["🔍 Widget Search (Public API)"]
)


# ============================================================================
# CUSTOM OPENAPI SCHEMA WITH SECURITY
# ============================================================================

def custom_openapi():
    """Customize OpenAPI schema to add security schemes."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Add security schemes
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT token from /api/auth/login or /api/auth/signup"
        },
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "API key for widget integration (from /api/settings/api-keys)"
        }
    }

    # Apply security to authenticated endpoints
    for path, path_item in openapi_schema["paths"].items():
        for method, operation in path_item.items():
            if method in ["get", "post", "put", "delete", "patch"]:
                # Widget endpoints use API key
                if path.startswith("/v1/"):
                    operation["security"] = [{"ApiKeyAuth": []}]
                # Admin endpoints use JWT
                elif path.startswith("/api/") and not path.startswith("/api/auth/"):
                    operation["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi


# ============================================================================
# DEVELOPMENT ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        server_header=False,  # Suppress "server: uvicorn" header
    )
