"""
Nexora Production - Database Connection & Session Management
With Row-Level Security (RLS) enforcement for tenant isolation.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import text

from app.core.config import get_settings

settings = get_settings()

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    pool_size=settings.DATABASE_POOL_SIZE,
    pool_pre_ping=True,
    echo=False,  # Set to True for SQL debugging
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for SQLAlchemy models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI routes to get database session.

    Usage:
        @app.get("/api/endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            # Use db session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def set_tenant_context(db: AsyncSession, tenant_id: uuid.UUID) -> None:
    """
    Set tenant context for Row-Level Security (RLS).

    CRITICAL: This MUST be called at the start of every request handler
    before any database queries. RLS policies filter all queries by this value.

    Args:
        db: Database session
        tenant_id: Tenant UUID to set as context

    Example:
        async with AsyncSessionLocal() as db:
            await set_tenant_context(db, tenant.id)
            # All subsequent queries are scoped to this tenant
            users = await db.execute(select(TeamMember))
    """
    if not tenant_id:
        raise ValueError("tenant_id is required for RLS enforcement")

    # Set PostgreSQL session variable for RLS policies
    await db.execute(
        text("SELECT set_tenant_context(:tenant_id)"),
        {"tenant_id": str(tenant_id)}
    )


async def clear_tenant_context(db: AsyncSession) -> None:
    """
    Clear tenant context (call at end of request).

    This is a safety measure to ensure no session reuse leaks tenant context.
    """
    await db.execute(
        text("SELECT set_config('app.current_tenant_id', '', TRUE)")
    )


@asynccontextmanager
async def tenant_scoped_session(tenant_id: uuid.UUID):
    """
    Context manager for tenant-scoped database session.

    Automatically sets and clears tenant context.

    Usage:
        async with tenant_scoped_session(tenant.id) as db:
            users = await db.execute(select(TeamMember))
            # All queries are tenant-scoped
    """
    async with AsyncSessionLocal() as session:
        try:
            await set_tenant_context(session, tenant_id)
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await clear_tenant_context(session)
            await session.close()


async def init_db():
    """
    Initialize database (create tables, run migrations).

    Called on application startup.
    """
    async with engine.begin() as conn:
        # Create all tables defined in models
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """
    Close database connections.

    Called on application shutdown.
    """
    await engine.dispose()
